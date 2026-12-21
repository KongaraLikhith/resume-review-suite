"""Calculate evidence-based JD fit and independent ATS estimates from JSON on stdin."""
import json
import math
import sys

WEIGHTS = dict(technical=30, experience=20, duties=15, tools=10, preferred=5,
               domain=5, credentials=5)
STATUS = {"strong": 1, "partial": .5, "transferable": .25,
          "keyword only": 0, "not demonstrated": 0, "requires validation": 0}


def coverage(pairs):
    return sum(v*w for v, w in pairs)/sum(w for _, w in pairs) if pairs else None


def calculate(data):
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
        pair = STATUS[row["status"]], weight(row)
        groups[row["group"]].append(pair)
        if row.get("required", row["group"] != "preferred"):
            required.append(pair)
    for row in data.get("terms", []):
        if type(row["present"]) is not bool:
            raise ValueError("Term presence must be boolean")
        terms.append((row["present"], weight(row)))
    parse = data.get("parse", [])
    points = {k: [coverage(v)*WEIGHTS[k], WEIGHTS[k]] for k, v in groups.items() if v}
    fit = coverage([(earned/maximum, maximum) for earned, maximum in points.values()])
    ats = None
    if terms and len(parse) == 5 and all(type(p) is bool for p in parse):
        ats = 50*coverage(terms)+10*sum(parse)
    def percent(pairs):
        return 100*coverage(pairs) if pairs else None
    return dict(jd=100*fit if fit is not None else None, ats=ats, points=points,
                required=percent(required), preferred=percent(groups["preferred"]),
                experience=percent(groups["experience"]))


if __name__ == "__main__":
    print(json.dumps(calculate(json.load(sys.stdin)), indent=2))
