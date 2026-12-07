"""Write results/site-cases.json: 16 cohort rows for the site's case bench, picked by a fixed rule, not by eye.

Rule: within the evaluation cohort (row index mod 5 in 1, 2, 3), for each archetype take the first 2 training errors
and the first 2 correct rows in row order. Percentiles are the share of cohort rows with a strictly lower error score.
"""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import sha256_file  # noqa: E402
from src import archetypes as A  # noqa: E402

EMB = os.path.join(PKG, "private", "code-xai", "data", "CE_cifar10_train.csv")
EMB_SHA256 = "81fa454bcb129d38f54e74d74480e526182a4ea1f66b0e360542f25d8dc206bd"
CLASSES = ("airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse", "ship", "truck")


def main():
    assert sha256_file(EMB) == EMB_SHA256, "embeddings changed"
    labels, preds, certainty, feats = A.load_embeddings(EMB)
    ind = A.neighbour_index(feats, k=5)
    nc = A.same_class_count(labels, ind)
    cats = A.archetype_from_count(nc)
    err = preds != labels
    rows = np.arange(len(labels))
    cohort = np.isin(rows % 5, (1, 2, 3))
    s_nc, s_cert = -nc[cohort].astype(float), -certainty[cohort]

    def pct(scores, v):
        return float((scores < v).mean())

    cases = []
    for a in range(4):
        for is_err in (True, False):
            pick = rows[cohort & (cats == a) & (err == is_err)][:2]
            for r in pick:
                cases.append({
                    "row": int(r), "true": CLASSES[labels[r]], "pred": CLASSES[preds[r]], "error": bool(err[r]),
                    "certainty": round(float(certainty[r]), 4), "same_class": int(nc[r]), "archetype": A.NAMES[a],
                    "neighbours": [{"row": int(n), "label": CLASSES[labels[n]], "same": bool(labels[n] == labels[r])} for n in ind[r]],
                    "pct_neighbour": round(pct(s_nc, -float(nc[r])), 4), "pct_certainty": round(pct(s_cert, -float(certainty[r])), 4),
                })
    out = {"embeddings_sha256": EMB_SHA256, "cohort_rows": int(cohort.sum()), "rule": __doc__.strip().split("\n\n")[1], "cases": cases}
    path = os.path.join(PKG, "results", "site-cases.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", len(cases), "cases")


if __name__ == "__main__":
    main()
