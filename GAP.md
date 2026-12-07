# Gap

Paper: Dablain, Bellinger, Krawczyk, Aha, Chawla, "Understanding imbalanced data: XAI & interpretable ML framework", Machine Learning 2024, DOI 10.1007/s10994-023-06414-w.

## Demonstrated

- On the 64-dimensional ResNet-32 embeddings of an imbalanced CIFAR-10 training set (100:1, 5,000 down to 50 images per class), a K = 5 neighbour count sorts training instances into safe, border, rare and outlier archetypes (Sect. 3.2), and safe plus border hold most true positives in every class (Fig. 2). The same holds for the other 4 datasets in the paper.
- Nearest-adversary class counts match validation false positives better than a random distribution (Table 2, CIFAR-10 KLD 0.5561 against 4.535). On 3 of 5 datasets Fisher's Discriminant Ratio has the lower KLD.
- Assumptions: one trained model per dataset, cross-entropy training for 200 epochs, Euclidean distance, K fixed at 5, no seeds or intervals reported.

## Reproducible here

- The archetype step, from the released embeddings, with no retraining: our code matches the released labels on 12,406 of 12,406 rows, and the Fig. 2 ordering holds on 10 of 10 classes of a 2,482-row development slice (BASELINE_FIDELITY.md).
- Not reproducible here at quick depth: Table 2, which needs validation-set predictions that are not released; the feature-map and colour analyses (Sect. 3.4, 3.5), which need the model and images.

## Weakness

- The paper presents archetypes as an explanation of where the model errs, but never compares them with the model's own confidence. The embedding feeds a linear classification head, and the released file holds the softmax certainty for every row. If certainty already ranks training errors as well as the neighbour count does, the archetype label adds little for locating errors.
- K = 5 and the thresholds are fixed; the paper does not report how many instances change archetype under another K.

## Prior work

- The archetype scheme comes from Napierala and Stefanowski (2016), cited by the paper, which labels instances in input space for tabular data. The paper moves it to CNN embedding space.
- Not searched at quick depth: later work comparing neighbour-based instance hardness with softmax confidence on these embeddings. The closest idea met in the reading is the Napierala and Stefanowski scheme itself, which does not involve a classifier's confidence.

## Outcomes

- Useful: a clear difference in training-error AUROC between the neighbour count and certainty, beyond a 0.02 margin, on a held-out cohort of the released rows. Either direction is informative.
- Tie: the 95% interval of the difference lies inside plus or minus 0.02.
- Failure: the interval crosses a margin bound, so the cohort cannot separate the two scores.
