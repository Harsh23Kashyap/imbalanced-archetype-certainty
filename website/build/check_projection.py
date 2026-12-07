"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    cases = json.load(open(os.path.join(PKG, "results", "site-cases.json")))
    if data.get("cases") != cases["cases"]:
        problems.append("cases differ from results/site-cases.json")
    if data.get("case_rule") != cases["rule"]:
        problems.append("case rule differs from results/site-cases.json")
    result = json.load(open(os.path.join(PKG, "results", "runs", "endpoint-1", "result.json")))
    for row in data.get("archetype_errors", []):
        if result["secondary_error_rate_by_archetype"][row["archetype"]] != [row["errors"], row["rows"]]:
            problems.append(f"archetype {row['archetype']} counts differ from result.json")
    if len(data.get("archetype_errors", [])) != 4:
        problems.append("archetype_errors does not have 4 rows")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
