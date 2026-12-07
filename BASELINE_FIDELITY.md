# Baseline fidelity

Written 2026-12-02 before the baseline ran. Evidence label for the baseline: released-output replay.

## Reported

- Archetype labelling (paper Sect. 3.2; code `arch_NNB.py` at commit 9496e71972a604c1f09a123367c52bf5daf9d36e): K = 5 nearest neighbours on the 64-dimensional ResNet-32 feature embeddings of the imbalanced CIFAR-10 training set; safe = 4 or 5 same-class neighbours, border = 2 or 3, rare = 1, outlier = 0. The authors release the input (`data/CE_cifar10_train.csv`, sha256 81fa454b...06bd) and the output of this step (`data/CE_cif_trn_NNB.csv`, sha256 6a3ed3ad...6a).
- Fig. 2, CIFAR-10 panel (page 10, read off the plot): within each of the 10 classes, the safe archetype holds the largest fraction of training-set true positives (about 0.75 to 1.0), border about 0.05 to 0.15, rare and outlier near 0.
- Table 2, CIFAR-10 row (NNB KLD 0.5561, FDR 0.5157, random 4.535) is not part of this baseline: it needs validation-set false positives per predicted class, and the repository releases only validation accuracy per class (`data/cif10_val_cls_acc.csv`), which gives misses per true class, not false positives per predicted class.

## Ours

- Our own labelling code (`src/archetypes.py`, written from the paper text and the MIT code) runs on the released embeddings file. No retraining, no model download.
- Check A (label agreement, all 12,406 rows): our archetype label and our 5 neighbour labels per row against the `cats` and `N0` to `N4` columns of the released output. This check uses no correctness information.
- Check B (Fig. 2 ordering, development slice only): rows whose 0-based row index is divisible by 5 (2,482 of 12,406 rows). For each class, the fraction of that class's correctly predicted rows (pred equals actual, from the released file) that fall in each archetype. Fig. 2's exact normalisation is not stated in the text read; we take "fraction of true positives within each archetype" to mean the share of a class's true positives per archetype, so the 4 shares sum to 1 per class.
- Setting differences: the released file has 12,406 rows; the paper's Table 1 says 12,046 training images. 12,406 is the count that exponential imbalance at 100:1 with 5,000 head images gives in the code's per-class counts (5,000 down to 50), so we treat 12,046 as a typo in the paper. scikit-learn 1.6.1 here; the upstream version is not pinned.

## Tolerance

- Check A passes if at least 99.5% of the 12,406 archetype labels match (at most 62 differences, allowed for tie order among equal distances under a different scikit-learn or BLAS build), and if at least 99.5% of rows have the same multiset of 5 neighbour labels.
- Check B passes if safe holds the largest true-positive share in at least 9 of 10 classes on the development slice. Classes with fewer than 5 development-slice true positives are reported but not counted against the rule.
- A miss on A means our pipeline is not the authors' pipeline and the extension stops until fixed. A miss on B alone is a discrepancy with the figure, recorded and kept, not a stop.

## Verdict

Run 2026-12-02 by `scripts/baseline_replay.py` through the heavy-job lock; output `results/baseline/baseline_replay.json`, log `results/baseline/baseline_replay.log`. Evidence label: released-output replay.

- Check A: 12,406 of 12,406 archetype labels match the released `cats` column (100%), 12,406 of 12,406 rows have the same 5 neighbour labels, and 12,406 of 12,406 true labels match. Within tolerance.
- Check B (development slice, 2,482 rows, 2,380 true positives): safe holds the largest true-positive share in 10 of 10 classes. Safe shares range from 0.821 (class 7, 28 true positives) to 0.995 (class 1, 584 true positives); border from 0.0 to 0.179; rare at most 0.014; outlier at most 0.111 (class 9, 9 true positives). Within tolerance, and consistent with the CIFAR-10 panel of Fig. 2 as read off the plot.
- Verdict: within tolerance. Our labelling pipeline reproduces the released archetype output exactly. Table 2 was not reproduced (no released validation false positives; see Reported).
