"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    val = json.load(open(os.path.join(PKG, "results", "endpoint-validation.json")))
    emb_hash = val["inputs"]["private/code-xai/data/CE_cifar10_train.csv"]
    cases = json.load(open(os.path.join(PKG, "results", "site-cases.json")))
    assert cases["embeddings_sha256"] == emb_hash, "site cases were drawn from a different embeddings file"
    result = json.load(open(os.path.join(PKG, "results", "runs", "endpoint-1", "result.json")))
    assert cases["cohort_rows"] == result["cohort_rows"], "site cases use a different cohort"
    data["cases"] = cases["cases"]
    data["case_rule"] = cases["rule"]
    data["archetype_errors"] = [{"archetype": a, "errors": result["secondary_error_rate_by_archetype"][a][0],
                                 "rows": result["secondary_error_rate_by_archetype"][a][1]} for a in ("safe", "border", "rare", "outlier")]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
