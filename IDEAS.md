# Ideas

## Candidates

1. Archetype count against softmax certainty for locating training errors. Score each released row by its same-class neighbour count (K = 5) and by the model's certainty, and compare their AUROC for "prediction differs from label". Needs only the released embeddings file; runs in seconds.
2. Archetype stability under K. Relabel with K = 10 (thresholds scaled by K) and report the share of rows that change archetype, overall and per class. Same data, seconds.
3. Distance metric. Cosine instead of Euclidean neighbours on the same embeddings; share of rows that change archetype. Same data, seconds.
4. Table 2 with a fresh model. Train ResNet-32 for a few CPU epochs and compute the nearest-adversary KLD against validation false positives. Does not fit the quick-depth time box; recorded, not chosen.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Napierala and Stefanowski (2016), the source of the safe, border, rare and outlier scheme, which works in input space and does not compare with a classifier's confidence. The paper itself does not report a confidence comparison in the sections read.

## Chosen hypothesis

Candidate 1, with candidate 2 kept as a secondary measure.

Mechanism: the ResNet-32 classifies each image by a linear map of the same 64-dimensional embedding that the archetypes are computed on, so its softmax certainty measures the margin to the decision boundary directly, per instance and on a continuous scale. The neighbour count measures local label agreement on a 6-level scale (0 to 5), so ties are frequent and an instance can sit in a pure neighbourhood but near the boundary. We therefore expect certainty to rank training errors better than the neighbour count.

Outcomes that can be told apart (difference = AUROC of negative neighbour count minus AUROC of negative certainty, 95% paired bootstrap interval):
- interval entirely below minus 0.02: certainty ranks errors better (hypothesis supported);
- interval entirely above plus 0.02: the neighbour count ranks errors better (hypothesis refuted);
- interval inside plus or minus 0.02: tie;
- anything else: inconclusive.

Mechanism check: among safe rows only (neighbour count 4 or 5), certainty should still separate errors from correct rows (AUROC above 0.5), which the neighbour count cannot do there by construction.
