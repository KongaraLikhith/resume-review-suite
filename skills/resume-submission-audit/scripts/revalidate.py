"""Reconcile two independently reviewed snapshots. No candidate data is persisted."""
import json
import math
import sys
from collections import Counter

STATES = {"resolved", "partial", "open", "unverified", "retired"}
PRIORITIES = {"P1", "P2", "P3"}


def field(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing {key}")
    return value.strip()


def index(snapshot):
    by_id = {}
    if not isinstance(snapshot.get("items"), list):
        raise ValueError("Supply the complete issue list")
    for issue in snapshot["items"]:
        key = field(issue, "id")
        if key in by_id:
            raise ValueError(f"Duplicate ID {key}")
        for k in ("request", "evidence", "location"):
            field(issue, k)
        status = field(issue, "status")
        if status not in STATES or issue.get("priority") not in PRIORITIES:
            raise ValueError(f"Invalid state or priority for {key}")
        if status == "retired":
            field(issue, "retirement_reason")
        if status in ("partial", "open", "unverified"):
            field(issue, "next")
        by_id[key] = issue
    return by_id


def score(snapshot, key):
    n = snapshot.get(key)
    if n is not None and (type(n) not in (float, int) or not math.isfinite(n) or not 0 <= n <= 100):
        raise ValueError(f"{key} must be null or a number between 0 and 100")
    return n


def compare(previous, current):
    if field(previous, "case") != field(current, "case"):
        raise ValueError("Different candidate records. Review them separately.")
    if field(previous, "version") == field(current, "version"):
        raise ValueError("Give each review version a distinct ID")
    same = all(field(previous, k) == field(current, k) for k in ("jd", "rubric", "cutoff"))
    prior, now = index(previous), index(current)
    missing = set(prior) - set(now)
    if missing:
        raise ValueError("Recheck every previous ID, including closed items: " + ", ".join(sorted(missing)))
    scores = {}
    for k in ("ats", "fit"):
        a, b = score(previous, k), score(current, k)
        scores[k] = {"before": a, "after": b, "delta": round(b-a, 2)
                     if same and a is not None and b is not None else None}
    rows, totals = [], Counter()
    for key, item in now.items():
        old = prior.get(key)
        if old and field(old, "request") != field(item, "request"):
            raise ValueError(f"Changed request under {key}. Preserve the original or create a new ID.")
        state = item["status"]
        if old is None:
            if state in ("resolved", "retired"):
                raise ValueError(f"New issue {key} must be actionable or unverified")
            change = "new"
        elif state == "retired":
            change = "retired"
        elif old["status"] == "resolved" and state in ("partial", "open"):
            change = "reopened"
        elif old["status"] == "resolved" and state == "resolved":
            change = "still resolved"
        else:
            change = state
        totals[change] += 1
        rows.append(dict(id=key, change=change, before=old, after=item))
    pending = sorted((i for i in now.values() if i["status"] not in ("resolved","retired")),
                     key=lambda i: i["priority"])
    return {"comparable": same, "scores": scores, "changes": rows, "counts": dict(totals),
            "outstanding": [i["id"] for i in pending],
            "open_blockers": [i["id"] for i in pending if i["priority"] == "P1"]}


if __name__ == "__main__":
    snapshots = json.load(sys.stdin)
    print(json.dumps(compare(snapshots["previous"], snapshots["current"]), indent=2))
