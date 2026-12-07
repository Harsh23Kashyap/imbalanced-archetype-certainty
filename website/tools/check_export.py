"""Accept a case-card export only if it ties back to the bundled data: same data hash, known claims, and case values
equal to the saved case. Usage: python3 website/tools/check_export.py <export.json> (run from the package folder)."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("row", "true", "pred", "error", "certainty", "same_class", "archetype", "neighbours", "pct_neighbour", "pct_certainty")


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no bundled data.json")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    problems = []
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own hash")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    cases = {c["row"]: c for c in data["cases"]}
    picked = [exp.get("case")] + ([exp["compare"]] if exp.get("compare") else [])
    for case in picked:
        if not isinstance(case, dict) or case.get("row") not in cases:
            problems.append("case row not in the bundled cases")
            continue
        for f in FIELDS:
            if case.get(f) != cases[case["row"]][f]:
                problems.append(f"row {case['row']}: {f} differs from the bundled case")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
