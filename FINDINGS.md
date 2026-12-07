# Findings

Paper: Dablain, Bellinger, Krawczyk, Aha, Chawla, "Understanding imbalanced data: XAI & interpretable ML framework", Machine Learning 2024, DOI 10.1007/s10994-023-06414-w. Data: the authors' released ResNet-32 embeddings of imbalanced CIFAR-10 (`CE_cifar10_train.csv`, 12,406 training rows, repository commit 9496e71, MIT).

## Primary result

On a held-out cohort of 7,443 training rows containing 300 training errors, the model's own softmax certainty ranks errors better than the K = 5 same-class neighbour count that defines the paper's archetypes.

- Neighbour count (negative, so fewer same-class neighbours means more likely an error): AUROC 0.879.
- Control, softmax certainty (negative): AUROC 0.952.
- Difference D = neighbour count minus certainty: -0.073, 95% paired bootstrap interval -0.099 to -0.046 (2,000 resamples, seed 20261202), half-width 0.026.
- The interval lies entirely below the preregistered margin of -0.02, and the half-width is under the 0.03 precision floor, so the protocol verdict is "certainty better (hypothesis supported)". Evidence label: actual local execution, separately implemented local validation, clean rerun.

## Mechanism and secondary measures

- Among cohort rows labelled safe (4 or 5 of 5 neighbours share the label), certainty still separates errors from correct rows with AUROC 0.981 (106 errors in 7,020 safe rows). Safe rows hold 106 of the 300 cohort errors, and the neighbour count can rank them only by the 4 against 5 split.
- Errors over rows per archetype in the cohort: safe 106 of 7,020, border 88 of 281, rare 53 of 79, outlier 53 of 63. Error rates rise from safe to outlier, as the paper's archetype ordering implies.
- Changing K from 5 to 10 (thresholds scaled) changes the archetype of 2.66% of cohort rows.

## Baseline (reproduction)

- Our archetype code, run on the released embeddings, matches the released archetype labels on 12,406 of 12,406 rows and the released 5 neighbour labels on 12,406 of 12,406 rows. Evidence label: released-output replay.
- On a 2,482-row development slice, the safe archetype holds the largest share of true positives in 10 of 10 classes, consistent with the CIFAR-10 panel of Fig. 2 as read off the plot.

## What failed or was not reproduced

- Table 2 (nearest-adversary KLD, CIFAR-10 NNB 0.5561, FDR 0.5157, random 4.535) was not reproduced: it needs validation-set false positives per predicted class, and the repository releases only per-class validation accuracy.
- The protocol text states a cohort of 7,444 rows, but the sealed rule (row index mod 5 in 1, 2, 3) gives 7,443, since the 12,406 rows split into folds of 2,482, 2,481, 2,481, 2,481 and 2,481. The rule defines the cohort, and the independent validator confirms these fold sizes. No amendment was written.
- The paper's Table 1 gives 12,046 training images, but the released file has 12,406, the count the code's 5,000 to 50 exponential class sizes produce. We treat 12,046 as a typo.

## Validation and rerun

- An independent validator (numpy and scikit-learn only, no shared code) recomputed every point value exactly and passed 24 of 24 checks; it rejected 7 of 7 planted corruptions. Its own bootstrap gave the same interval to 6 decimal places.
- A clean rerun in the same locked environment matched the first run on 25 of 25 result fields.

## Limits

- One trained model, one training run, the CIFAR-10 training set only. The result says nothing about validation-set errors, the other 4 datasets in the paper, or Table 2.
- These are training errors on rows the network was trained on. Certainty on training rows reflects fit, and the comparison may differ on held-out images.
- Rows share neighbours, so they are not fully independent. The bootstrap ignores this clustering and the interval is approximate.
- The paper's aim is to explain where a model errs, not to detect errors. This study measures only the narrower question of ranking errors; it does not test whether archetypes help a person understand them.

## Unrun

- Table 2 reproduction: needs validation predictions from the authors' Google Drive model or a retrained ResNet-32. Not attempted at quick depth.
- Novelty search for earlier comparisons of neighbour-based hardness with softmax confidence on CNN embeddings. Not searched at quick depth.
