"""Write private Word feedback and print the same candidate-facing text for chat."""
from decimal import Decimal
from io import BytesIO
import json
import re
import argparse
import hashlib
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def clean(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Each field must contain plain text")
    value = " ".join(value.split())
    if re.search(r"\b(?:recruiter|manager|internal)[ -]only\b|\binternal comparison sample\b", value, re.I):
        raise ValueError("Remove private review labels and notes before export")
    return value


# Private anchors support review. They must never be printed in the candidate copy.
LIMIT = r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
RULES = {
    "length": (rf"\b{LIMIT}[\s-]*(?:pages?|bullets?|points? per role)\b|"
               rf"\b(?:cut|trim|condense|reduce|shorten|limit|tighten|keep|cap)\b.{{0,55}}"
               rf"\b(?:summary|resume|bullets?|pages?|experience)\b.{{0,25}}\b{LIMIT}\b|"
               r"\b(?:fewer bullets|too many bullets|too many pages|cut the summary)\b"),
    "education": r"\b(?:education|degree|diploma|academic credentials|schooling|bachelor'?s|master'?s)\b",
    "layout": (r"\b(?:move|convert|reformat|replace|remove|change|switch|put|use|rebuild)\b"
               r".{0,60}\b(?:contact (?:details|info\w*|line)|plain (?:text|paragraphs?)|"
               r"tables?|columns?|margins?|fonts?|layout)\b|"
               r"\b(?:contact|table|column)\w*\b.{0,40}\b(?:paragraphs?|plain text)\b"),
    "seniority": r"\b(?:senior|sr\.?|seniority|headline)\b",
    "lifecycle": (r"\b(?:end of (?:life|support)|eol|unsupported version|out of support|"
                  r"support (?:has )?(?:ended|expired)|obsolete|deprecated)\b"),
}


def targets(text):
    words = "zero one two three four five six seven eight nine ten".split()
    return {(str(words.index(n)) if n in words else n, unit.rstrip("s"))
            for n, unit in re.findall(rf"\b({LIMIT})[\s-]*(pages?|bullets?)\b", text)}


def check_advice(value, basis=None, anchor=""):
    text = re.sub(r"[-‐‑–—]", " ", clean(value).lower())
    if re.search(r"\b(?:lost|deducted|deduction of)\s*\d|\d(?:\.\d+)?\s*points?\s*(?:lost|off|deducted)|\d\s*/\s*100", text):
        raise ValueError("Generate numeric deductions from the ledger only")
    for name, pattern in RULES.items():
        if not re.search(pattern, text):
            continue
        if name == "length" and basis == "limit" and targets(text) and targets(text) <= targets(anchor):
            continue
        if name == "education" and basis in {"jd", "request"} and re.search(pattern, anchor):
            if not re.search(r"\b(?:no|without|omit|not required|do not)\b", anchor):
                continue
        if name == "layout" and basis == "parse" and re.search(
                r"missing|lost|omitted|merged|scrambled|misread|unreadable|out of order|truncated", anchor):
            continue
        if name == "seniority":
            if basis is None and not re.search(r"headline|title|drop|remove|downgrade|replace", text):
                continue
            if basis == "scope" and re.search(
                    r"autonom|design|ownership|mentor|leadership|complexity|incident|responsibilit", anchor):
                continue
        if name == "lifecycle" and basis == "timeline" and re.search(r"\b(?:19|20)\d\d\b", anchor):
            if re.search(r"release|use window|migration|deployment|project dates", anchor):
                continue
        raise ValueError("Review unsupported advice about " + name)


def validate_item(item, record):
    basis = item.get("basis")
    if basis not in {"jd", "request", "limit", "scope", "timeline", "parse", "defect"}:
        raise ValueError("Identify the source of each change")
    anchor = clean(item.get("anchor"))
    if basis in {"jd", "request", "limit"}:
        sources = {"jd": ["jd_text"], "request": ["instructions"],
                   "limit": ["jd_text", "instructions"]}[basis]
        if not any(anchor in " ".join(record.get(k, "").split()) for k in sources):
            raise ValueError("Unmatched source quotation")
    elif len(anchor.split()) < 4:
        raise ValueError("Document the observed defect or evidence")
    advice = " ".join(clean(item[k]) for k in ("section", "action", "reason", "suggestion", "question")
                      if k in item)
    check_advice(advice, basis, re.sub(r"[-‐‑–—]", " ", anchor.lower()))


class ReviewedLoss(dict):
    """An in-memory deduction with a calculator-supplied citation."""


def deductions(record, key, label):
    """Use full precision for validation and balance displayed tenths by largest remainder."""
    value = record.get(key)
    entries = record.get("losses", {}).get(key)
    if value is None:
        if entries:
            raise ValueError("No losses for unavailable scores")
        reason = clean(record.get("unavailable", {}).get(key))
        check_advice(reason)
        return label + " unavailable. " + reason
    if not isinstance(entries, list):
        raise ValueError("Supply itemized losses for " + key)
    amounts, reasons = [], []
    for entry in entries:
        if set(entry) != {"lost", "reason"}:
            raise ValueError("Each deduction needs a loss and a reason")
        loss = entry["lost"]
        if type(loss) not in (int, float) or not 0 < loss <= 100:
            raise ValueError("Invalid point loss")
        reason = clean(entry["reason"])
        check_advice(reason.split(" JD line ")[0] if isinstance(entry, ReviewedLoss) else reason)
        reasons.append(reason)
        amounts.append(Decimal(str(loss)) * 10)
    if abs(sum(amounts) + Decimal(str(value))*10 - 1000) > Decimal("0.00001"):
        raise ValueError("Unreconciled losses for " + key)
    if not entries:
        return label + " has no deductions."
    units = [int(a) for a in amounts]
    extra = 1000 - int(Decimal(f"{value:.1f}")*10) - sum(units)
    order = sorted(range(len(units)), key=lambda i: amounts[i]-units[i], reverse=True)
    for i in order[:extra]:
        units[i] += 1
    if len(units) == 1 and isinstance(entries[0], ReviewedLoss):
        return f"{label} lost {units[0]/10:.1f} points. {reasons[0]}"
    details = [f"−{u/10:.1f}  {r}" for u, r in zip(units, reasons)]
    return f"{label} lost {sum(units)/10:.1f} points. " + " • ".join(details)


def validate_feedback(record):
    for key in ("role", "score_note", "strength", "next"):
        if key in record:
            check_advice(record[key])
    for item in record["changes"]:
        validate_item(item, record)
    status = record.get("adoption")
    if status not in {"verified", "partial", "unverified", "unavailable", "not applicable"}:
        raise ValueError("Disclose employer technology verification status")
    note = clean(record.get("adoption_note"))
    check_advice(note)
    return f"Employer technology verification — {status}. {note}"


def paragraphs(record):
    if set(record) - {"role", "strength", "changes", "next", "sample", "ats", "fit", "prior_ats", "prior_fit", "comparison_valid", "score_note",
                      "losses", "unavailable", "adoption", "adoption_note", "jd_text", "instructions"}:
        raise ValueError("Pass only candidate-facing fields")
    if type(record.get("sample", False)) is not bool:
        raise ValueError("sample must be a boolean")
    items = record["changes"]
    if not isinstance(items, list):
        raise ValueError("changes must be a list")
    disclosure = validate_feedback(record)
    yield "Title", "Sample resume feedback" if record.get("sample") else "Resume feedback"
    yield "Role", clean(record["role"])
    comparable = record.get("comparison_valid") is True
    def score(key):
        n = record.get(key)
        if n is None:
            return "unavailable"
        if type(n) not in (int, float) or not 0 <= n <= 100:
            raise ValueError("Use a score from 0 to 100 or null")
        return f"{n:.1f}".removesuffix(".0") + "/100"
    yield "Heading 1", "Estimated scores"
    for key, label in (("ats","ATS compatibility"), ("fit","JD match")):
        line = label + "   " + score(key)
        if comparable and record.get("prior_" + key) is not None:
            line += "  (previously " + score("prior_" + key) + ")"
        yield "Normal", line
        yield "Normal", deductions(record, key, label)
    if record.get("score_note"):
        yield "Normal", clean(record["score_note"])
    yield "Normal", disclosure
    if record.get("strength"):
        yield "Normal", clean(record["strength"])
    if not items:
        yield "Normal", "No resume changes are requested for this role."
    for i, item in enumerate(items, 1):
        if set(item) - {"type", "section", "action", "reason", "question", "suggestion", "basis", "anchor"}:
            raise ValueError("Unexpected feedback field")
        tag = item["type"]
        if tag not in ("Clarify", "Revise", "Optional"):
            raise ValueError("Invalid action type")
        key = "question" if tag == "Clarify" else "suggestion"
        if ("suggestion" if tag == "Clarify" else "question") in item:
            raise ValueError("Separate unconfirmed details from supported edits")
        yield "Heading 1", f"{i}. {tag} — {clean(item['section'])}"
        yield "Normal", clean(item["action"]) + " " + clean(item["reason"])
        lead = "Question to answer" if tag == "Clarify" else "Suggested wording"
        yield "Heading 2", lead
        yield "Normal", clean(item[key])
    if items or record.get("next"):
        yield "Heading 1", "Next step"
        yield "Normal", clean(record.get("next", "Return your revised resume or answer any open questions."))


def build(record, output):
    lines = list(paragraphs(record))
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Inches(11), Inches(8.5)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
    doc.core_properties.author = doc.core_properties.last_modified_by = ""
    doc.core_properties.comments = ""
    doc.core_properties.title = lines[0][1]
    doc.styles.add_style("Role", 1)
    for name, size in [("Normal", 12), ("Title", 19), ("Role", 13), ("Heading 1", 15),
                       ("Heading 2", 12), ("Footer", 10)]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = name not in ("Normal", "Footer")
        style.font.color.rgb = RGBColor.from_string("000000")
        for font in style.element.xpath("./w:rPr/w:rFonts"):
            for attr in list(font.attrib):
                if attr.lower().endswith("theme"):
                    del font.attrib[attr]
        for el in style.element.xpath("./w:pPr/w:pBdr|./w:rPr/w:spacing"):
            el.getparent().remove(el)
        fmt = style.paragraph_format
        fmt.space_before = Pt(12 if name == "Heading 1" else 0)
        fmt.space_after = Pt(3 if name == "Heading 2" else 6)
        fmt.line_spacing = 1.1
        fmt.widow_control = True
        fmt.keep_with_next = name not in ("Normal", "Footer")
    footer = sec.footer.paragraphs[0]
    footer.alignment = 1
    page = OxmlElement("w:fldSimple")
    page.set(qn("w:instr"), "PAGE")
    footer._p.append(page)
    for i, (style, text) in enumerate(lines):
        p = doc.add_paragraph(text, style)
        if style == "Normal" and i + 1 < len(lines) and lines[i + 1][0] == "Heading 2":
            p.paragraph_format.keep_with_next = True
        if i and lines[i-1][0] == "Heading 2":
            p.paragraph_format.left_indent = Inches(.18)
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    if [p.text for p in Document(buffer).paragraphs] != [text for _, text in lines]:
        raise ValueError("Feedback export does not match chat")
    with output.open("xb") as stream:
        stream.write(buffer.getvalue())
    return "\n\n".join(text for _, text in lines)


def bind_review(record, result):
    """Derive scores and candidate-safe citations from the same private ledger."""
    if not result.get("rubric_id") or not result.get("case_id"):
        raise ValueError("Use the frozen review result")
    payload = {k: v for k, v in result.items() if k != "review_id"}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if hashlib.sha256(encoded.encode()).hexdigest() != result.get("review_id"):
        raise ValueError("Review changed since scoring. Rerun the calculation.")
    record = dict(record)
    if "losses" in record:
        raise ValueError("The review supplies the losses")
    record["losses"] = {}
    explanations = record.pop("explanations", {})
    for key, source in (("ats", "ats"), ("fit", "jd")):
        if key in record and record[key] != result[source]:
            raise ValueError("Feedback score differs from review")
        record[key] = result[source]
        losses = []
        for row in result["breakdown"][source] or []:
            if not row["lost"]:
                continue
            reason = clean(explanations.get(key, {}).get(row["id"]))
            check_advice(reason)
            check_advice(row["location"])
            if row.get("jd_quote"):
                reason += f' {row["jd_location"]} reads “{row["jd_quote"]}”.'
            reason += " Resume check — " + clean(row["location"])
            losses.append(ReviewedLoss(lost=row["lost"], reason=reason))
        record["losses"][key] = losses
    if "adoption" in record and record["adoption"] != result["adoption"]:
        raise ValueError("Feedback research status differs from review")
    if not record.get("changes") and any(i["code"] == "required_evidence_gap" for i in result["issues"]):
        raise ValueError("Provide a targeted clarification for missing required evidence")
    record["adoption"] = result["adoption"]
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    record = json.loads(args.input.read_text(encoding="utf-8"))
    if args.review:
        record = bind_review(record, json.loads(args.review.read_text(encoding="utf-8")))
    print(build(record, args.output))
