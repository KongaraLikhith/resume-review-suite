"""Write private Word feedback and print the same candidate-facing text for chat."""
import json
import re
import sys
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


def paragraphs(record):
    if set(record) - {"role", "strength", "changes", "next", "sample", "ats", "fit", "prior_ats", "prior_fit", "comparison_valid", "score_note"}:
        raise ValueError("Pass only candidate-facing fields")
    if type(record.get("sample", False)) is not bool:
        raise ValueError("sample must be a boolean")
    items = record["changes"]
    if not isinstance(items, list):
        raise ValueError("changes must be a list")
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
    yield "Normal", clean(record.get("score_note", "ATS compatibility reflects keyword coverage and readability. JD match reflects the experience documented for this role."))
    if record.get("strength"):
        yield "Normal", clean(record["strength"])
    if not items:
        yield "Normal", "No resume changes are requested for this role."
    for i, item in enumerate(items, 1):
        if set(item) - {"type", "section", "action", "reason", "question", "suggestion"}:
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
    with output.open("xb") as stream:
        doc.save(stream)
    return "\n\n".join(text for _, text in lines)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("feedback.py private-input.json new-feedback.docx")
    print(build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])))
