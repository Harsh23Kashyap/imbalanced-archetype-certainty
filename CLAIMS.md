# Claims

Every sentence and number that will appear on the site or in the email, with its evidence label and evidence pointers. Source of truth: claims.json.

## C1

On a held-out cohort of 7,443 training rows containing 300 training errors, softmax certainty ranks errors better than the K = 5 same-class neighbour count behind the paper's archetypes.

- Label: actual local execution
- Evidence: `results/runs/endpoint-1/result.json#/cohort_rows`, `results/runs/endpoint-1/result.json#/cohort_errors`, `results/runs/endpoint-1/result.json#/verdict`, `results/endpoint-validation.json#/recomputed/cohort_rows`
- Display values: 7,443, 300, 5

## C2

Neighbour count AUROC 0.879 against softmax certainty AUROC 0.952.

- Label: separately implemented local validation
- Evidence: `results/runs/endpoint-1/result.json#/auroc_neg_nc`, `results/runs/endpoint-1/result.json#/auroc_neg_certainty`, `results/endpoint-validation.json#/recomputed/auroc_neg_nc`, `results/endpoint-validation.json#/recomputed/auroc_neg_certainty`
- Display values: 0.879, 0.952

## C3

Difference -0.073, 95% paired bootstrap interval -0.099 to -0.046, entirely below the preregistered -0.02 margin.

- Label: separately implemented local validation
- Evidence: `results/runs/endpoint-1/result.json#/diff_nc_minus_certainty`, `results/runs/endpoint-1/result.json#/ci95`, `results/runs/endpoint-1/result.json#/margin`, `results/endpoint-validation.json#/recomputed/ci95`
- Display values: -0.073, 95%, -0.099, -0.046, -0.02

## C4

Half-width 0.026, under the 0.03 precision floor, from 2,000 bootstrap resamples.

- Label: actual local execution
- Evidence: `results/runs/endpoint-1/result.json#/ci_halfwidth`, `results/runs/endpoint-1/result.json#/reps`, `PROTOCOL.md`
- Display values: 0.026, 0.03, 2,000

## C5

Among safe rows, certainty still separates errors with AUROC 0.981 (106 errors in 7,020 rows).

- Label: separately implemented local validation
- Evidence: `results/runs/endpoint-1/result.json#/mechanism_auroc_certainty_within_safe`, `results/runs/endpoint-1/result.json#/mechanism_safe_rows`, `results/runs/endpoint-1/result.json#/mechanism_safe_errors`, `results/endpoint-validation.json#/recomputed/mechanism_auroc_certainty_within_safe`
- Display values: 0.981, 106, 7,020

## C6

Errors over rows per archetype: safe 106 of 7,020, border 88 of 281, rare 53 of 79, outlier 53 of 63.

- Label: actual local execution
- Evidence: `results/runs/endpoint-1/result.json#/secondary_error_rate_by_archetype`, `results/endpoint-validation.json#/recomputed/secondary_error_rate_by_archetype`
- Display values: 106, 7,020, 88, 281, 53, 79, 63

## C7

Changing K from 5 to 10 changes the archetype of 2.66% of cohort rows.

- Label: actual local execution
- Evidence: `results/runs/endpoint-1/result.json#/secondary_archetype_change_k5_to_k10`
- Display values: 5, 10, 2.66%

## C8

Our archetype code matches the released archetype labels on 12,406 of 12,406 rows.

- Label: released-output replay
- Evidence: `results/baseline/baseline_replay.json#/check_a/archetype_match`, `results/baseline/baseline_replay.json#/rows`
- Display values: 12,406

## C9

On a 2,482-row development slice, safe holds the largest true-positive share in 10 of 10 classes.

- Label: released-output replay
- Evidence: `results/baseline/baseline_replay.json#/check_b/dev_rows`, `results/baseline/baseline_replay.json#/check_b/classes_safe_top`
- Display values: 2,482, 10

## C10

An independent validator passed 24 of 24 checks and rejected 7 of 7 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/endpoint-validation.json#/checks`, `results/endpoint-validation.json#/corruption_tests`, `results/endpoint-validation.json#/passed`
- Display values: 24, 7

## C11

A clean rerun matched the first run on 25 of 25 result fields.

- Label: clean rerun
- Evidence: `results/rerun.json#/compared`, `results/rerun.json#/matched`
- Display values: 25

## C12

Table 2 (nearest-adversary KLD) was not reproduced: the repository releases no validation-set false positives.

- Label: unrun
- Evidence: `BASELINE_FIDELITY.md`, `PROTOCOL.md`
- Display values: 2
