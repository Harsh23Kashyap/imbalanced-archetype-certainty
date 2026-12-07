"""Independent validator for the sealed endpoint run.

Written from PROTOCOL.md and the raw data only; it imports nothing from src/ or scripts/.
Usage: python validate_endpoint.py <run_dir> <output_json>
"""
import hashlib
import json
import os
import sys

import numpy as np
from sklearn.neighbors import NearestNeighbors

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private", "code-xai", "data", "CE_cifar10_train.csv")
EXPECTED_SHA = "81fa454bcb129d38f54e74d74480e526182a4ea1f66b0e360542f25d8dc206bd"
EXACT = 1e-9  # point values are deterministic
CI_TOL = 0.005  # own bootstrap stream, so bounds agree only approximately
MARGIN = 0.02


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load():
    raw = np.loadtxt(DATA, delimiter=",", skiprows=1)
    return raw[:, 0].astype(int), raw[:, 1].astype(int), raw[:, 2], raw[:, 3:]


def same_class_count(y, emb, k):
    nn = NearestNeighbors(n_neighbors=k + 1, metric="euclidean").fit(emb)
    idx = nn.kneighbors(emb, return_distance=False)[:, 1:]
    return (y[idx] == y[:, None]).sum(axis=1)


def archetype(count, k):
    safe, border = (4, 2) if k == 5 else (8, 4)
    return np.where(count >= safe, "safe", np.where(count >= border, "border", np.where(count >= 1, "rare", "outlier")))


def auroc(score, positive):
    """Mann-Whitney AUROC with mid-ranks for ties."""
    order = np.argsort(score, kind="mergesort")
    s = score[order]
    ranks = np.empty(len(s))
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        ranks[i:j + 1] = (i + j) / 2.0 + 1.0
        i = j + 1
    r = np.empty(len(s))
    r[order] = ranks
    n1 = positive.sum()
    n0 = len(positive) - n1
    return (r[positive].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0)


def bootstrap_ci(a, b, err, seed, reps):
    rng = np.random.default_rng(seed)
    pos, neg = np.flatnonzero(err), np.flatnonzero(~err)
    diffs = np.empty(reps)
    for r in range(reps):
        sel = np.concatenate([rng.choice(pos, len(pos)), rng.choice(neg, len(neg))])
        e = err[sel]
        diffs[r] = auroc(a[sel], e) - auroc(b[sel], e)
    return [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]


def verdict(lo, hi):
    if hi < -MARGIN:
        return "certainty better (hypothesis supported)"
    if lo > MARGIN:
        return "neighbour count better (refuted)"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie"
    return "inconclusive"


def recompute(y, pred, cert, emb, cohort=None, with_ci=True, seed=20261202, reps=2000):
    n = len(y)
    if cohort is None:
        cohort = np.isin(np.arange(n) % 5, [1, 2, 3])
        if (pred[cohort] != y[cohort]).sum() < 200:
            cohort = np.isin(np.arange(n) % 5, [1, 2, 3, 4])
    c5 = same_class_count(y, emb, 5)
    c10 = same_class_count(y, emb, 10)
    err = (pred != y)[cohort]
    a, b = -c5[cohort].astype(float), -cert[cohort]
    out = {"cohort_rows": int(cohort.sum()), "cohort_errors": int(err.sum()),
           "auroc_neg_nc": auroc(a, err), "auroc_neg_certainty": auroc(b, err)}
    out["diff_nc_minus_certainty"] = out["auroc_neg_nc"] - out["auroc_neg_certainty"]
    arch5, arch10 = archetype(c5, 5)[cohort], archetype(c10, 10)[cohort]
    safe = arch5 == "safe"
    out["mechanism_auroc_certainty_within_safe"] = auroc(b[safe], err[safe])
    out["mechanism_safe_rows"] = int(safe.sum())
    out["mechanism_safe_errors"] = int(err[safe].sum())
    out["secondary_archetype_change_k5_to_k10"] = float((arch5 != arch10).mean())
    out["secondary_error_rate_by_archetype"] = {k: [int(err[arch5 == k].sum()), int((arch5 == k).sum())]
                                                for k in ("safe", "border", "rare", "outlier")}
    if with_ci:
        out["ci95"] = bootstrap_ci(a, b, err, seed, reps)
    return out


def compare(rec, res):
    """Checks of a result dict against a recomputation; returns a list of {name, ok, detail}."""
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    for key in ("cohort_rows", "cohort_errors", "mechanism_safe_rows", "mechanism_safe_errors"):
        add(f"count {key}", res.get(key) == rec[key], f"reported {res.get(key)}, recomputed {rec[key]}")
    for key in ("auroc_neg_nc", "auroc_neg_certainty", "diff_nc_minus_certainty",
                "mechanism_auroc_certainty_within_safe", "secondary_archetype_change_k5_to_k10"):
        v = res.get(key)
        ok = isinstance(v, (int, float)) and abs(v - rec[key]) <= EXACT
        add(f"value {key}", ok, f"reported {v}, recomputed {rec[key]!r}")
    add("archetype error and row counts", res.get("secondary_error_rate_by_archetype") == rec["secondary_error_rate_by_archetype"],
        f"recomputed {rec['secondary_error_rate_by_archetype']}")
    by = res.get("secondary_error_rate_by_archetype", {})
    add("identity: archetype rows and errors sum to cohort",
        sum(v[1] for v in by.values()) == res.get("cohort_rows") and sum(v[0] for v in by.values()) == res.get("cohort_errors"),
        "sums over safe, border, rare, outlier")
    add("identity: mechanism counts equal safe archetype", by.get("safe") == [res.get("mechanism_safe_errors"), res.get("mechanism_safe_rows")], "")
    try:
        d = res["auroc_neg_nc"] - res["auroc_neg_certainty"]
        lo, hi = res["ci95"]
        add("identity: D equals AUROC difference", abs(d - res["diff_nc_minus_certainty"]) <= EXACT, f"{d!r}")
        add("identity: half-width equals half the interval", abs((hi - lo) / 2 - res["ci_halfwidth"]) <= EXACT, f"{(hi - lo) / 2!r}")
        add("identity: interval contains D", lo <= res["diff_nc_minus_certainty"] <= hi, f"[{lo}, {hi}]")
        add("verdict follows the decision rule", res.get("verdict") == verdict(lo, hi), f"rule gives {verdict(lo, hi)!r}")
    except (KeyError, TypeError, ValueError) as exc:
        add("identities computable", False, repr(exc))
    if "ci95" in rec:
        lo_r, hi_r = rec["ci95"]
        ci = res.get("ci95", [None, None])
        ok = all(isinstance(x, (int, float)) for x in ci) and abs(ci[0] - lo_r) <= CI_TOL and abs(ci[1] - hi_r) <= CI_TOL
        add("interval matches an independent bootstrap within 0.005", ok, f"reported {ci}, independent [{lo_r:.6f}, {hi_r:.6f}]")
        add("independent bootstrap gives the same verdict", verdict(lo_r, hi_r) == res.get("verdict"), verdict(lo_r, hi_r))
    add("settings seed, reps, margin", (res.get("seed"), res.get("reps"), res.get("margin")) == (20261202, 2000, MARGIN), "")
    return checks


def main(run_dir, out_path):
    result_path = os.path.join(run_dir, "result.json")
    with open(result_path) as f:
        res = json.load(f)
    data_sha = sha256(DATA)
    y, pred, cert, emb = load()
    n = len(y)
    rec = recompute(y, pred, cert, emb)
    checks = [{"name": "data sha256 matches PROTOCOL.md", "ok": data_sha == EXPECTED_SHA, "detail": data_sha},
              {"name": "result records the same data sha256", "ok": res.get("embeddings_sha256") == EXPECTED_SHA, "detail": ""},
              {"name": "row count 12,406", "ok": n == 12406, "detail": str(n)}]
    folds = np.bincount(np.arange(n) % 5)
    checks.append({"name": "split: fold sizes and cohort excludes fold 0", "ok": folds.tolist() == [2482, 2481, 2481, 2481, 2481] and rec["cohort_rows"] == 3 * 2481,
                   "detail": f"fold sizes {folds.tolist()}; PROTOCOL.md text says 7,444 cohort rows but its rule (index mod 5 in 1, 2, 3) gives {3 * 2481}"})
    checks.append({"name": "error floor 200 met, so fold 4 not added", "ok": rec["cohort_errors"] >= 200, "detail": str(rec["cohort_errors"])})
    checks += compare(rec, res)
    passed = all(c["ok"] for c in checks)

    # Planted corruptions: each must make the comparison fail.
    rng = np.random.default_rng(7)
    corruption_tests = []

    def planted(name, r=None, data=None, cohort=None):
        r = dict(res) if r is None else r
        if data is None and cohort is None:
            rc = rec
        else:
            yy, pp, cc, ee = data if data is not None else (y, pred, cert, emb)
            rc = recompute(yy, pp, cc, ee, cohort=cohort, with_ci=False)
            rc["ci95"] = rec["ci95"]
        bad = [c["name"] for c in compare(rc, r) if not c["ok"]]
        corruption_tests.append({"name": name, "rejected": bool(bad), "failed_checks": bad[:4]})

    perm = rng.permutation(n)
    planted("reorder rows of the data (hash check bypassed)", data=(y[perm], pred[perm], cert[perm], emb[perm]))
    r = json.loads(json.dumps(res))
    r["auroc_neg_certainty"] += 1e-4
    planted("score change: certainty AUROC plus 0.0001", r=r)
    r = json.loads(json.dumps(res))
    r["ci95"][1] = 0.0
    planted("score change: interval upper bound set to 0", r=r)
    cohort = np.isin(np.arange(n) % 5, [1, 2, 3])
    first_err = np.flatnonzero(cohort & (pred != y))[0]
    cohort2 = cohort.copy()
    cohort2[first_err] = False
    planted("membership change: one cohort error row dropped", cohort=cohort2)
    cohort3 = cohort.copy()
    cohort3[np.flatnonzero(np.arange(n) % 5 == 0)[:50]] = True
    planted("membership change: 50 development rows added", cohort=cohort3)
    y2 = y.copy()
    i = np.flatnonzero(cohort & (pred == y))[0]
    y2[i] = (y2[i] + 1) % 10
    planted("label flip: one correct cohort row given another true label", data=(y2, pred, cert, emb))
    r = json.loads(json.dumps(res))
    r["secondary_error_rate_by_archetype"]["safe"][0] += 1
    planted("count change: one extra safe error", r=r)

    out = {"validator": "validate/validate_endpoint.py",
           "inputs": {os.path.relpath(result_path, PKG): sha256(result_path),
                      "private/code-xai/data/CE_cifar10_train.csv": data_sha,
                      "PROTOCOL.md": sha256(os.path.join(PKG, "PROTOCOL.md"))},
           "passed": passed, "checks": checks, "corruption_tests": corruption_tests,
           "recomputed": {"primary_endpoint": rec["diff_nc_minus_certainty"], **{k: v for k, v in rec.items() if k != "diff_nc_minus_certainty"}},
           "notes": "Point values recomputed exactly; the bootstrap interval uses this validator's own random stream (numpy default_rng, seed 20261202), so it is compared within 0.005 and by verdict."}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in corruption_tests), "of": len(corruption_tests)}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
