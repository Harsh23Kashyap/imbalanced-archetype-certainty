"""Sealed runner for the primary endpoint in PROTOCOL.md. Refuses to start without a matching seal and never overwrites a result."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import append_progress, check_seal, open_new, sha256_file  # noqa: E402
from src import archetypes as A  # noqa: E402

EMB = os.path.join(PKG, "private", "code-xai", "data", "CE_cifar10_train.csv")
EMB_SHA256 = "81fa454bcb129d38f54e74d74480e526182a4ea1f66b0e360542f25d8dc206bd"
SEED = 20261202
REPS = 2000
MARGIN = 0.02
MIN_ERRORS = 200


def cohort_mask(n, errors):
    """Folds 1, 2 and 3 of row index mod 5; fold 4 is added only if the first three hold fewer than MIN_ERRORS errors."""
    fold = np.arange(n) % 5
    mask = np.isin(fold, (1, 2, 3))
    if errors[mask].sum() < MIN_ERRORS:
        mask = np.isin(fold, (1, 2, 3, 4))
    return mask


def verdict(lo, hi, margin=MARGIN):
    if hi < -margin:
        return "certainty better (hypothesis supported)"
    if lo > margin:
        return "archetype count better (hypothesis refuted)"
    if lo >= -margin and hi <= margin:
        return "tie within margin"
    return "inconclusive"


def evaluate(labels, preds, certainty, feats):
    nc = A.same_class_count(labels, A.neighbour_index(feats, k=5))
    err = preds != labels
    m = cohort_mask(len(labels), err)
    point, lo, hi = A.paired_bootstrap(-nc[m].astype(float), -certainty[m], err[m], REPS, SEED)
    safe = m & (nc >= 4)
    nc10 = A.same_class_count(labels, A.neighbour_index(feats, k=10))
    changed = A.archetype_from_count(nc, 5) != A.archetype_from_count(nc10, 10)
    return {
        "cohort_rows": int(m.sum()), "cohort_errors": int(err[m].sum()),
        "auroc_neg_nc": A.auroc(-nc[m], err[m]), "auroc_neg_certainty": A.auroc(-certainty[m], err[m]),
        "diff_nc_minus_certainty": point, "ci95": [lo, hi], "ci_halfwidth": (hi - lo) / 2,
        "verdict": verdict(lo, hi),
        "mechanism_auroc_certainty_within_safe": A.auroc(-certainty[safe], err[safe]),
        "mechanism_safe_rows": int(safe.sum()), "mechanism_safe_errors": int(err[safe].sum()),
        "secondary_archetype_change_k5_to_k10": float(changed[m].mean()),
        "secondary_error_rate_by_archetype": {
            A.NAMES[a]: [int(err[m & (A.archetype_from_count(nc) == a)].sum()),
                         int((m & (A.archetype_from_count(nc) == a)).sum())] for a in range(4)},
    }


def main(out_dir):
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        sys.exit("refusing to run: no seal at results/freeze.json")
    problems = check_seal(PKG)
    if problems:
        sys.exit(f"refusing to run: seal check failed: {problems}")
    if sha256_file(EMB) != EMB_SHA256:
        sys.exit("refusing to run: embeddings file hash differs from the registered one")
    result_path = os.path.join(out_dir, "result.json")
    if os.path.exists(result_path):
        sys.exit(f"refusing to overwrite {result_path}")
    progress = os.path.join(out_dir, "progress.jsonl")
    os.makedirs(out_dir, exist_ok=True)
    append_progress(progress, {"t": time.time(), "event": "start"})
    res = evaluate(*A.load_embeddings(EMB))
    res.update({"seed": SEED, "reps": REPS, "margin": MARGIN, "embeddings_sha256": EMB_SHA256})
    with open_new(result_path) as f:
        json.dump(res, f, indent=1)
    append_progress(progress, {"t": time.time(), "event": "done", "verdict": res["verdict"]})
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "runs", "endpoint-1"))
