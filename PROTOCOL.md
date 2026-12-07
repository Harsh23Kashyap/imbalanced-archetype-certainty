# Protocol: neighbour archetypes against softmax certainty for locating training errors

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal`, which hashes this file, the runner, the library, the tests and the lockfile into `results/freeze.json`. The baseline (released-output replay) and a development-fold check ran before the seal; see BASELINE_FIDELITY.md and results/exposure-ledger.md.

## Question

On the released ResNet-32 embeddings of imbalanced CIFAR-10 (Dablain et al., Machine Learning 2024), does the same-class neighbour count behind the paper's archetypes rank training-set errors better or worse than the model's own softmax certainty?

## Hypothesis

Certainty ranks training errors better than the neighbour count, because the classifier is a linear map of the same embedding, so certainty measures the margin per instance on a continuous scale, while the neighbour count is a 6-level measure of local label agreement. Supported if the 95% interval of AUROC(negative neighbour count) minus AUROC(negative certainty) lies entirely below minus 0.02.

## Data

`CE_cifar10_train.csv` from https://github.com/dd1github/XAI_for_Imbalanced_Learning at commit 9496e71972a604c1f09a123367c52bf5daf9d36e (MIT), sha256 81fa454bcb129d38f54e74d74480e526182a4ea1f66b0e360542f25d8dc206bd: 12,406 training rows, each with true label, predicted label, certainty and 64 embedding values. The runner checks this hash before it starts. No other data.

## Evaluation cohort

- Rule fixed now: rows whose 0-based index mod 5 is 1, 2 or 3 (7,444 of 12,406 rows). If they hold fewer than 200 errors, fold 4 is added (9,924 rows). Fold 0 is the development fold (2,482 rows) and is never part of the evaluation.
- Neighbours are searched over all 12,406 rows, as in the paper, so every row's archetype is the one the paper's code assigns; only the scoring is restricted to the cohort.
- Why 3 folds: the development fold has 102 errors in 2,482 rows (4.1%) and a 95% half-width of 0.042 for the difference. Half-width scales about as one over the square root of the error count, so the precision floor of 0.03 needs about 200 errors. Two folds (4,962 rows) would give about 204 expected errors, too close to the floor; 3 folds give about 306 expected errors and a projected half-width of about 0.024. This is the smallest fold count that clears the floor with room for a lower error rate.

## Methods

- Neighbours: scikit-learn `NearestNeighbors` with 6 neighbours, Euclidean distance, first column dropped as the self match (as in `arch_NNB.py`); neighbour count = number of the 5 neighbours sharing the row's true label. Our code reproduced the released labels on 12,406 of 12,406 rows.
- Error: predicted label differs from true label.
- Scores: negative neighbour count and negative certainty, so a higher score means more likely an error. AUROC by the Mann-Whitney formula with mid-ranks for ties.
- Interval: paired bootstrap, 2,000 resamples of cohort rows drawn separately within errors and within correct rows, percentile 95% interval, seed 20261202.
- Mechanism check: AUROC of negative certainty for errors among safe rows only (neighbour count 4 or 5) in the cohort. If the mechanism holds, this is above 0.5, which the neighbour count cannot achieve on these rows except through the 4 against 5 split.

## Control

The model's own softmax certainty from the same released file: it uses the same trained network and the same rows, needs no extra training, and is the standard first signal for misclassification detection. It is the strongest control that uses exactly the information the archetypes use.

## Primary endpoint

Difference D = AUROC(negative neighbour count) minus AUROC(negative certainty) on the evaluation cohort, with its 95% paired bootstrap interval. Numerical target for support: upper bound of the interval below minus 0.02.

## Analysis plan

- Independent unit: one training image (one row). Rows share neighbours, so they are not fully independent; the bootstrap ignores this clustering, and the interval is read as approximate. No further clustering correction at quick depth.
- Minimum detectable effect: with a projected half-width of 0.024, a difference beyond about 0.044 in either direction is resolved against the 0.02 margin. The development fold showed minus 0.058.
- Sample size: 7,444 rows, about 306 errors expected; floor 200 errors (fold 4 added below it).
- Discordant-pair floor: not applicable, since this is an AUROC comparison and not a paired binary test; the error-count floor of 200 plays that role.
- Equivalence margin for a tie: plus or minus 0.02 in AUROC.
- Decision: interval entirely below minus 0.02 means certainty better (supported); entirely above plus 0.02 means neighbour count better (refuted); inside plus or minus 0.02 means tie; otherwise inconclusive.
- One run, seed 20261202. No other seeds or scores are tried on the cohort.

## Secondary measures

- AUROC of each score separately.
- Mechanism check value and its row and error counts.
- Share of cohort rows whose archetype changes from K = 5 to K = 10 (thresholds scaled: safe at least 8, border at least 4, rare at least 1).
- Error count over row count per archetype in the cohort.

## Costs

CPU only: 2 neighbour searches over 12,406 x 64 values and 2,000 bootstrap resamples, expected under 2 minutes (estimate). No downloads, no GPU, no paid service.

## Rerun tolerance

The computation is deterministic given the seed and the lockfile. A clean rerun must give the same cohort, error count and AUROC values to 6 decimal places, and the same verdict. Any difference is a reproducibility failure to be explained in an amendment.

## Failure handling

- Seal mismatch or input hash mismatch: the runner exits without writing a result; fix by an amendment and a new seal, never by editing sealed files in place.
- Runner crash: the partial `progress.jsonl` is kept; a new run directory is used for the retry and both are reported.
- An inconclusive verdict is reported as inconclusive; the cohort is not enlarged after the result is seen beyond the fold-4 rule above.

## Validation scope

Covers only this one model, one training run and the CIFAR-10 training set as released by the authors. It says nothing about validation-set errors, the other 4 datasets, or Table 2. The result concerns locating errors, not whether archetypes help explain them, which is the paper's broader aim.

## Unrun

- The endpoint itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_endpoint.py`
- Table 2 (nearest-adversary KLD): needs validation predictions from the authors' Google Drive model or a retrained ResNet-32; not attempted at quick depth.
- Novelty search for prior comparisons of neighbour hardness with softmax confidence: not searched (quick depth).
