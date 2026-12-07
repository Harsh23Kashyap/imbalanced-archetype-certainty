"""Released-output replay: our archetype labels against the authors' released CE_cif_trn_NNB.csv, and the Fig. 2 ordering on the development slice."""
import json
import os
import sys

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import open_new, sha256_file  # noqa: E402
from src import archetypes as A  # noqa: E402

DATA = os.path.join(PKG, "private", "code-xai", "data")
EMB = os.path.join(DATA, "CE_cifar10_train.csv")
REL = os.path.join(DATA, "CE_cif_trn_NNB.csv")
OUT = os.path.join(PKG, "results", "baseline", "baseline_replay.json")


def main():
    labels, preds, _, feats = A.load_embeddings(EMB)
    ind = A.neighbour_index(feats, k=5)
    nc = A.same_class_count(labels, ind)
    cats = A.archetype_from_count(nc)

    rel = pd.read_csv(REL)
    rel_cats = rel["cats"].to_numpy().astype(int)
    rel_nb = np.sort(rel[[f"N{i}" for i in range(5)]].to_numpy().astype(int), axis=1)
    our_nb = np.sort(labels[ind], axis=1)
    cat_match = int((cats == rel_cats).sum())
    nb_match = int((our_nb == rel_nb).all(axis=1).sum())
    label_match = int((rel["actual"].to_numpy().astype(int) == labels).sum())

    dev = A.dev_mask(len(labels))
    share, counts = A.tp_share(labels, preds, cats, dev)
    counted = [c for c in range(10) if counts[c] >= 5]
    safe_top = [c for c in counted if share[c].argmax() == A.SAFE]

    n = len(labels)
    result = {
        "inputs": {"embeddings_sha256": sha256_file(EMB), "released_output_sha256": sha256_file(REL)},
        "rows": n,
        "check_a": {
            "archetype_match": cat_match, "neighbour_multiset_match": nb_match, "label_column_match": label_match,
            "archetype_match_rate": cat_match / n, "neighbour_match_rate": nb_match / n,
            "pass": cat_match / n >= 0.995 and nb_match / n >= 0.995,
        },
        "check_b": {
            "dev_rows": int(dev.sum()),
            "tp_counts_per_class": counts.tolist(),
            "tp_share_per_class": {A.NAMES[a]: share[:, a].round(4).tolist() for a in range(4)},
            "classes_counted": counted, "classes_safe_top": safe_top,
            "pass": len(safe_top) >= 9 if len(counted) == 10 else len(safe_top) >= len(counted) - 1,
        },
    }
    with open_new(OUT) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"check_a": result["check_a"], "check_b_pass": result["check_b"]["pass"],
                      "safe_top": f"{len(safe_top)}/{len(counted)}"}, indent=1))


if __name__ == "__main__":
    main()
