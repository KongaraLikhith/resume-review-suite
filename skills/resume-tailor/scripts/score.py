"""Calculate evidence-based JD fit and independent ATS estimates from JSON on stdin."""
import json
import hashlib
from datetime import date
import math
import sys

import argparse
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET
from zipfile import ZipFile

# These are review signals. Never remove words from protected names automatically.
FILLER = re.compile(
    r"\b(?:concepts?|(?:good |strong |basic |working |sound |solid |in depth |practical |extensive )?"
    r"knowledge (?:of|in|on|about)|(?:basic|working|strong|good|sound|solid|deep) "
    r"(?:knowledge|understanding|familiarity)|understanding of|familiar(?:ity)? with|"
    r"expos(?:ure|ed) to|aware(?:ness)? of|proficien(?:t|cy) (?:in|with)|"
    r"(?:hands on |extensive |practical )?experience (?:in|with|of|on)|"
    r"experienced (?:in|with)|well versed (?:in|with)|worked (?:on|with)|"
    r"responsible for|involved in|skilled (?:at|in)|basics of|fundamentals of)\b", re.I)
CLAIM_ONLY = re.compile(
    r"^(?:[\w+#. ]{1,50} (?:knowledge|experience|expertise|fundamentals|basics|proficiency|"
    r"exposure|familiarity|understanding)|hands on (?:with )?[\w+#. ]{1,50})[.!]?$", re.I)
LABEL = re.compile(r"^(?:technical skills|skills|technologies|tech stack|environment|tools|languages)\s*[:|]")
NEGATED = re.compile(r"\b(?:never|did not|didn't|no experience|not involved|no hands on|only observed)\b")
WORD = re.compile(r"[\w+#.]+")
HEADING = re.compile(
    r"(?:(?:professional|work|technical|industry|project|relevant|selected|prior|"
    r"employment|additional|related|research|internship|career|volunteer) )*experience[:.]?")
ACTION = re.compile(
    r"\b(?:built|build|wrote|write|troubleshot|rebuilt|drove|taught|rewrote|found|caught|"
    r"led|lead|ran|run|cut|met|fixed|set up|wrote|reduced|grew|made|won|delivered|"
    r"(?:implement|develop|design|stop|stopp|cancel|deploy|monitor|deliver|maintain|support|test|"
    r"document|debug|debugg|prevent|detect|diagnos|manag|automat|operat|integrat|configur|"
    r"reduc|eliminat|resolv|restor|optimi[zs]|improv|migrat|refactor|troubleshoot|"
    r"analy[sz]|validat|creat|standardi[zs]|reconcil|tun|administer|provision|"
    r"investigat|upgrad|recover|increas|enabl|replac|remov|add|audit|secur|"
    r"establish|architect|engineer|programm|convert|mitigat|mentor|rewrit|coordinat|"
    r"identif|train|collaborat|process|triag|restart|rebuild|enhanc|repair|publish|"
    r"cancelled|streamlin|maintain|construct|check|verif|clarif|consolidat|isolat|"
    r"standardiz|transform|creat|lower|broaden|generat|extend|customiz|track|introduc)"
    r"(?:e|ed|d|ing|s|es|ied|y)?)\b")


def normalized(text):
    value = unicodedata.normalize("NFKC", text).casefold()
    value = re.sub(r"[\u200b-\u200d\ufeff\u00ad]", "", value)
    return " ".join(re.sub(r"[\u2010-\u2015-]", " ", value).split()).strip(" •▪◦●\t")


def vague(text):
    value = normalized(text)
    if HEADING.fullmatch(value):
        return False
    # Do not confuse a named deliverable or product with a generic skills label.
    value = re.sub(r"\bproofs? of concept\b", "prototype", value)
    value = re.sub(r"\bknowledge (base|graph|management|transfer)\b", "resource", value)
    return bool(FILLER.search(value) or CLAIM_ONLY.fullmatch(value)
                or re.search(r"\b(?:hands on|experience|knowledge|familiarity|exposure)\s*[:|]", value))


def read_resume(path):
    path = Path(path)
    if path.suffix.lower() in (".txt", ".md"):
        return path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() != ".docx":
        raise ValueError("Use DOCX or extracted UTF-8 text. Inspect PDF layout separately.")
    lines = []
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with ZipFile(path) as doc:
        parts = ["word/document.xml"] + sorted(p for p in doc.namelist()
                   if re.fullmatch(r"word/(header|footer)\d+\.xml", p))
        if sum(doc.getinfo(p).file_size for p in parts) > 16_000_000:
            raise ValueError("Inspect large documents separately.")
        for part in parts:
            root = ET.fromstring(doc.read(part))
            for para in root.iter(w + "p"):
                pieces = []
                for node in para.iter():
                    if node.tag == w + "t":
                        pieces.append(node.text or "")
                    elif node.tag in {w + "tab", w + "br", w + "cr"}:
                        pieces.append(" ")
                lines.append("".join(pieces))
    return "\n".join(lines)


def scan(text, protected=()):
    """Report locations only. Review possible false positives against the source."""
    findings, prior, starts = [], [], Counter()
    if not text.strip():
        findings.append({"code": "no_text"})
    for i, fact in enumerate(protected, 1):
        if not fact or fact not in text:
            findings.append({"code": "missing_locked_text", "item": i})
    for i, raw in enumerate(text.splitlines(), 1):
        line = normalized(raw)
        if not line:
            continue
        if vague(line):
            findings.append({"code": "vague_wording", "line": i})
        words = WORD.findall(line.rstrip("."))
        if len(words) < 5 or len(words) > 180:
            continue
        if ACTION.match(line):
            starts[words[0]] += 1
            if starts[words[0]] >= 3:
                findings.append({"code": "repeated_opening", "line": i})
        # Exact and near copies, including a different opening verb.
        for j, old in prior:
            if words == old:
                kind = "duplicate"
            elif min(len(words), len(old)) >= 8 and SequenceMatcher(
                    None, words[1:], old[1:], autojunk=False).ratio() >= .84:
                kind = "near_duplicate"
            else:
                continue
            findings.append({"code": kind, "line": i, "other": j})
            break
        prior.append((i, words))
    return findings


def period(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
        raise ValueError("Use YYYY-MM for known dates. Leave unknown dates empty.")
    return value


def check_claims(rows):
    checked, issues = {}, []
    for claim in rows:
        key = claim["id"]
        if not key or key in checked:
            raise ValueError("Each technology claim needs a unique ID")
        codes = []
        dates = {k: period(claim[k]) for k in ("start", "end", "release", "use", "adoption")
                 if claim.get(k)}
        start, end = dates.get("start"), dates.get("end")
        release, use, adoption = (dates.get(k) for k in ("release", "use", "adoption"))
        if not all((start, end, release, claim.get("release_source"), claim.get("employer"),
                    claim.get("technology"))):
            codes.append("incomplete_timeline")
        if start and end and (start > end or (use and not start <= use <= end)):
            codes.append("invalid_role_dates")
        if release and ((end and release > end) or (use and release > use)):
            codes.append("release_after_claim")
        if release and start and release > start and not use:
            codes.append("confirm_first_use")
        if not claim.get("candidate_basis"):
            codes.append("missing_personal_evidence")
        public = (adoption and claim.get("adoption_source") and start and end
                  and start <= adoption <= (use or end) and (not release or release <= adoption))
        if not public:
            codes.append("internal_only" if claim.get("internal_confirmation")
                         else "unverified_adoption")
        if claim.get("architecture") != "checked":
            codes.append("review_architecture")
        state = ("conflict" if set(codes) & {"invalid_role_dates", "release_after_claim"}
                        else "review" if set(codes) - {"internal_only"} else "supported")
        checked[key] = (state, claim.get("technology") or "")
        issues.extend({"claim": key, "code": code} for code in codes)
    return checked, issues


def effective(row, text, claims):
    """Never equate a caller's positive label with proof of practical work."""
    status = row["status"]
    if not STATUS[status]:
        return status, None
    practical = row.get("hands_on", row["group"] in {"technical", "tools", "duties"})
    if type(practical) is not bool:
        raise ValueError("hands_on must be boolean")
    if not practical:
        if row["group"] in {"technical", "tools", "duties"} and not row.get("knowledge_requirement"):
            return "requires validation", "missing_jd_exception"
        return status, None
    quote = normalized(row.get("evidence") or "")
    if not quote:
        return "requires validation", "missing_example"
    if vague(quote) or LABEL.match(quote) or NEGATED.search(quote):
        return "requires validation", "unsupported_wording"
    if len(WORD.findall(quote)) < 4 or not ACTION.search(quote):
        return "requires validation", "check_specific_action"
    if not row.get("location") or row.get("section") not in {"experience", "project"}:
        return "requires validation", "missing_project_location"
    if not any(quote == normalized(line) for line in text.splitlines()):
        return "requires validation", "unmatched_quote"
    if row["group"] in {"technical", "tools"} or row.get("claim_ids"):
        ids = row.get("claim_ids", [])
        if not ids or not isinstance(ids, list) or any(i not in claims for i in ids):
            return "requires validation", "missing_technology_check"
        remainder = quote
        for ident in ids:
            tool = normalized(claims[ident][1])
            if not tool or not re.search(r"(?<!\w)" + re.escape(tool) + r"(?!\w)", quote):
                return "requires validation", "tool_not_in_quote"
            remainder = re.sub(r"(?<!\w)" + re.escape(tool) + r"(?!\w)", " ", remainder)
        # A verb attached to a bare product list still lacks an action on a system.
        tokens = re.findall(r"\w+", ACTION.sub(" ", remainder))
        context = [word for word in tokens if word not in
                   {"i", "we", "the", "a", "an", "on", "in", "at", "using", "and", "or",
                    "with", "for", "of", "my", "by", "to", "as", "various", "several",
                    "different", "multiple", "projects", "applications", "systems", "solutions"}]
        if len(context) < 2:
            return "requires validation", "missing_task_context"
        if any(claims[i][0] == "conflict" for i in ids):
            return "requires validation", "contradicted_timeline"
        if any(claims[i][0] == "review" for i in ids):
            return status, "timeline_review"
    return status, None


WEIGHTS = dict(technical=30, experience=20, duties=15, tools=10, preferred=5,
               domain=5, credentials=5)
STATUS = {"strong": 1, "partial": .5, "transferable": .25,
          "keyword only": 0, "not demonstrated": 0, "requires validation": 0}


def coverage(pairs):
    return sum(v*w for v, w in pairs)/sum(w for _, w in pairs) if pairs else None


def fingerprint(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


def freeze(plan):
    """Build a candidate-independent, reusable rubric from reviewed JD clauses."""
    jd = plan["jd_text"]
    rows = []
    ids, names = set(), set()
    for raw in plan["criteria"]:
        if set(raw) - {"id", "group", "line", "quote", "required", "primary", "weight",
                       "terms", "knowledge_requirement", "hands_on", "weight_quote"}:
            raise ValueError("Only JD criteria belong in a rubric")
        key, line, quote = raw["id"], raw["line"], raw["quote"]
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", key) or key in ids:
            raise ValueError("Use stable unique criterion IDs")
        ids.add(key)
        if (type(line) is not int or not 1 <= line <= len(jd.splitlines())
                or not quote.strip() or quote not in jd.splitlines()[line-1]):
            raise ValueError("Check exact JD quote and one-based line for " + key)
        group = raw["group"]
        if group not in WEIGHTS or type(raw["required"]) is not bool:
            raise ValueError("Specify group and required status")
        if group == "preferred" and raw["required"]:
            raise ValueError("Preferred items cannot be mandatory")
        primary = raw.get("primary", False)
        if type(primary) is not bool or (group == "preferred" and primary):
            raise ValueError("Invalid primary flag")
        weight = raw.get("weight", 2 if primary else 1)
        if type(weight) not in (float, int) or not math.isfinite(weight) or weight <= 0:
            raise ValueError("Invalid criterion weight")
        if "weight" in raw:
            source = raw.get("weight_quote", "")
            if not source.strip() or source not in jd or not any(
                    float(x) == weight for x in re.findall(r"\d+(?:\.\d+)?", source)):
                raise ValueError("Explicit weights require a matching JD quote")
        terms = raw.get("terms", [])
        if not isinstance(terms, list):
            raise ValueError("Use a list of approved terms")
        for term in terms:
            if not isinstance(term, str) or not normalized(term) or normalized(term) in names:
                raise ValueError("Remove duplicate or empty ATS terms")
            names.add(normalized(term))
        if raw.get("knowledge_requirement") and raw["knowledge_requirement"] not in quote:
            raise ValueError("Quote the knowledge exception")
        rows.append(dict(raw, terms=sorted(terms), primary=primary))
    if not rows:
        raise ValueError("No JD criteria")
    result = dict(jd_text=jd, criteria=sorted(rows, key=lambda r: r["id"]), rubric="0.3")
    return dict(result, rubric_id=fingerprint(result))


def research(data):
    claims = data.get("claims", [])
    mode = data.get("browsing")
    if mode not in ("available", "unavailable", "restricted"):
        raise ValueError("Declare browsing availability")
    if mode != "available" and not data.get("limitation", "").strip():
        raise ValueError("Explain the research limitation")
    if not claims and not data.get("no_claims_reason", "").strip():
        raise ValueError("Inventory claims or explain why none apply")
    log = {}
    for claim in claims:
        entry = claim.get("research", {})
        if mode != "available":
            log[claim["id"]] = mode
            continue
        result = entry.get("result")
        if result not in ("corroborated", "inconclusive", "blocked"):
            raise ValueError("Missing research outcome for " + claim["id"])
        if not entry.get("query", "").strip() or not entry.get("finding", "").strip():
            raise ValueError("Record the public query and finding")
        if result == "corroborated":
            if not (claim.get("adoption") and claim.get("adoption_source")
                    and claim.get("release") and claim.get("release_source")):
                raise ValueError("Missing dated adoption or release evidence")
            for field in ("release", "adoption"):
                if not re.fullmatch(r"https?://[^\s]+", claim[field+"_source"]):
                    raise ValueError("Use a source URL")
                date.fromisoformat(entry[field+"_published"])
            if any(i["code"] == "unverified_adoption" for i in check_claims([dict(
                    claim, internal_confirmation=False)])[1]):
                raise ValueError("Adoption outside the documented window")
        elif claim.get("adoption") or claim.get("adoption_source"):
            raise ValueError("Separate unverified and public adoption evidence")
        log[claim["id"]] = result
    return log


def review(frozen, data):
    plan = freeze(frozen)
    if plan != frozen:
        raise ValueError("Rubric drift detected. Restore the saved rubric.")
    if set(data) - {"resume_text", "evidence", "claims", "protected", "parse", "browsing",
                    "limitation", "no_claims_reason", "layout", "parse_notes"}:
        raise ValueError("Case inputs cannot override the rubric")
    evidence, text = data["evidence"], data["resume_text"]
    if not text.strip() or set(evidence) != {r["id"] for r in plan["criteria"]}:
        raise ValueError("Supply the resume and exactly one assessment per criterion")
    log = research(data)
    rows, terms, trace = [], [], {}
    visible = normalized(text)
    for rule in plan["criteria"]:
        key = rule["id"]
        ev = evidence[key]
        if set(ev) - {"status", "evidence", "location", "claim_ids", "section", "alternatives", "searched"}:
            raise ValueError("Evidence cannot change weights or requirements")
        row = {k: v for k, v in rule.items() if k not in ("terms", "line", "quote", "weight_quote")}
        row.update(jd_quote=rule["quote"], jd_location="JD line "+str(rule["line"]), **ev)
        rows.append(row)
        found = [term for term in rule["terms"] if re.search(
            r"(?<!\w)" + re.escape(normalized(term)) + r"(?!\w)", visible)]
        if rule["terms"]:
            terms.append(dict(id=key, present=bool(found), weight=row.get("weight", 2 if row["primary"] else 1)))
        trace[key] = dict(jd_quote=rule["quote"], jd_location=row["jd_location"], matched_terms=found)
    result = calculate(dict(data, requirements=rows, terms=terms, jd_text=plan["jd_text"]))
    for row in rows:
        key = row["id"]
        chosen = row["alternatives"][result["choices"][key]] if "alternatives" in row else row
        passage = chosen.get("evidence", "")
        location = chosen.get("location", "")
        if passage:
            if not location.strip() or passage not in text:
                raise ValueError("Check resume excerpt and location for " + key)
        elif not row.get("searched", "").strip() or STATUS[result["applied"][key]]:
            raise ValueError("Record the actual evidence or sections searched for " + key)
        trace[key].update(resume_quote=passage, location=location if passage else row["searched"])
    for group in ("ats", "jd"):
        for index, item in enumerate(result["breakdown"][group] or []):
            if group == "ats" and index >= len(terms):
                if item["lost"] and not data.get("parse_notes", {}).get(item["id"], "").strip():
                    raise ValueError("Locate the parsing failure")
                item["location"] = data.get("parse_notes", {}).get(item["id"])
            else:
                item.update(trace[item["id"]])
    layout = data.get("layout", "unavailable")
    if layout not in ("checked", "unavailable", "failed"):
        raise ValueError("Invalid rendered layout status")
    if layout == "failed":
        result["gate"] = "NOT READY"
    if layout != "checked" or any(v in ("blocked", "restricted", "unavailable") for v in log.values()):
        result["issues"].append({"code": "incomplete_review"})
        if result["gate"] == "MANUAL CHECKS REQUIRED":
            result["gate"] = "NEEDS REVIEW"
    verified = list(log.values()).count("corroborated")
    adoption = ("not applicable" if not log else "unavailable" if data["browsing"] != "available"
                else "verified" if verified == len(log) else "partial" if verified else "unverified")
    result.update(rubric_id=plan["rubric_id"], case_id=fingerprint(data), adoption=adoption,
                  execution=dict(method="calculator", criteria=len(rows), term_groups=len(terms),
                                 parsing=data.get("parse"), layout=layout, browsing=data["browsing"],
                                 limitation=data.get("limitation"), research=log, corroborated=verified,
                                 architecture=sum(c.get("architecture") == "checked" for c in data.get("claims", [])),
                                 chronology_flags=[i for i in result["issues"] if "claim" in i]))
    result["review_id"] = fingerprint(result)
    return result


def calculate(data):
    text = data.get("resume_text", "")
    checked, issues = check_claims(data.get("claims", []))
    issues.extend(scan(text, data.get("protected", [])))
    applied, choices, criteria, term_ids = {}, {}, [], []
    jd_text = data.get("jd_text")
    if jd_text is not None and (not isinstance(jd_text, str) or not jd_text.strip()):
        raise ValueError("Provide the full JD for citation checks")
    groups = {k: [] for k in WEIGHTS}
    required, terms, seen = [], [], set()
    def weight(row):
        w = row.get("weight", 2 if row.get("primary") else 1)
        if type(w) not in (int, float) or not math.isfinite(w) or w <= 0:
            raise ValueError("Weight must be positive")
        return w
    for row in data["requirements"]:
        if not row["id"] or row["id"] in seen:
            raise ValueError("Use unique nonempty criterion IDs")
        seen.add(row["id"])
        if jd_text is not None:
            quote = row.get("jd_quote", "")
            if not quote.strip() or quote not in jd_text or not row.get("jd_location", "").strip():
                raise ValueError("Check JD quotation and location for " + row["id"])
        if "alternatives" in row:
            options = row["alternatives"]
            keys = {"status", "evidence", "section", "location", "claim_ids"}
            if (not isinstance(options, list) or len(options) < 2 or keys.intersection(row)
                    or any(not isinstance(o, dict) or "status" not in o or set(o) - keys for o in options)):
                raise ValueError("Use separate complete evidence objects for OR branches")
            results = [effective({**row, **o}, text, checked) for o in options]
            best = max(range(len(results)), key=lambda i: STATUS[results[i][0]])
            choices[row["id"]] = best
            status, reason = results[best]
        else:
            status, reason = effective(row, text, checked)
        applied[row["id"]] = status
        if reason:
            issues.append({"criterion": row["id"], "code": reason})
        if (row.get("primary") or row.get("required", row["group"] != "preferred")) and status != "strong":
            issues.append({"criterion": row["id"], "code": "required_evidence_gap"})
        pair = STATUS[status], weight(row)
        groups[row["group"]].append(pair)
        criteria.append((row, pair))
        if row.get("required", row["group"] != "preferred"):
            required.append(pair)
    for row in data.get("terms", []):
        values = row.get("any_of", [row.get("present")])
        if (not isinstance(values, list) or any(type(v) is not bool for v in values)
                or ("any_of" in row and ("present" in row or len(values) < 2))):
            raise ValueError("Supply one boolean present or a list of alternative booleans")
        ident = row.get("id", len(terms) + 1)
        if ident in term_ids:
            raise ValueError("Duplicate ATS term ID")
        term_ids.append(ident)
        terms.append((any(values), weight(row)))
    parse = data.get("parse", [])
    points = {k: [coverage(v)*WEIGHTS[k], WEIGHTS[k]] for k, v in groups.items() if v}
    fit = coverage([(earned/maximum, maximum) for earned, maximum in points.values()])
    ats = None
    if terms and len(parse) == 5 and all(type(p) is bool for p in parse):
        ats = 50*coverage(terms)+10*sum(parse)
    def item(label, maximum, credit, reason):
        return dict(id=label, available=maximum, earned=maximum*credit,
                    lost=maximum*(1-credit), reason=reason)
    total = sum(maximum for _, maximum in points.values())
    jd_rows = []
    for row, (credit, w) in criteria:
        group = row["group"]
        maximum = 100 * WEIGHTS[group] / total * w / sum(x for _, x in groups[group])
        jd_rows.append(dict(item(row["id"], maximum, credit, applied[row["id"]]),
                            jd_quote=row.get("jd_quote"), jd_location=row.get("jd_location")))
    ats_rows = None
    if ats is not None:
        term_weight = sum(w for _, w in terms)
        ats_rows = [item(key, 50*w/term_weight, present, "visible" if present else "missing term")
                    for key, (present, w) in zip(term_ids, terms)]
        labels = ["selectable text", "reading order", "contact and job dates",
                  "headings and bullets", "clean extraction"]
        ats_rows.extend(item(key, 10, ok, "pass" if ok else "parse failure")
                        for key, ok in zip(labels, parse))
    def percent(pairs):
        return 100*coverage(pairs) if pairs else None
    if not terms or ats is None or fit is None:
        issues.append({"code": "incomplete_scoring_inputs"})
    conflict = any(i["code"] in {"release_after_claim", "invalid_role_dates",
                   "missing_locked_text"} for i in issues)
    low = (fit is not None and fit < .7) or (ats is not None and ats < 70)
    review = any(i["code"] not in {"internal_only", "repeated_opening"} for i in issues)
    gate = ("NOT READY" if low or conflict else "NEEDS REVIEW"
            if review or fit < .85 or ats < 85 else "MANUAL CHECKS REQUIRED")
    return dict(choices=choices, breakdown={"jd": jd_rows, "ats": ats_rows},
                gate=gate, issues=issues, applied=applied, jd=100*fit if fit is not None else None, ats=ats, points=points,
                required=percent(required), preferred=percent(groups["preferred"]),
                experience=percent(groups["experience"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--scan", help="Scan a DOCX or text file without a JD")
    mode.add_argument("--resume", help="Cross-check JSON evidence from stdin against this file")
    mode.add_argument("--freeze", action="store_true", help="Freeze JD criteria from stdin")
    mode.add_argument("--review", help="Grade a private case against a frozen rubric")
    args = parser.parse_args()
    if args.freeze:
        result = freeze(json.load(sys.stdin))
    elif args.review:
        result = review(json.loads(Path(args.review).read_text(encoding="utf-8")), json.load(sys.stdin))
    elif args.scan:
        result = {"issues": scan(read_resume(args.scan))}
    else:
        payload = json.load(sys.stdin)
        if args.resume:
            payload["resume_text"] = read_resume(args.resume)
        result = calculate(payload)
    print(json.dumps(result, indent=2))
