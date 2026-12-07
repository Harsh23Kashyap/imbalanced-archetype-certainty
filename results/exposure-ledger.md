# Exposure ledger

What was looked at before the seal, so the reader can judge how blind the evaluation is. Evaluation cohort: rows whose 0-based index mod 5 is 1, 2 or 3 (7,444 of 12,406 rows), plus fold 4 only if those hold fewer than 200 errors.

| Date | What was seen | Rows | Touches endpoint on the evaluation cohort? |
|---|---|---|---|
| 2026-12-02 | Row count and class counts of the embeddings file (5,000 down to 50 per class) | all 12,406 | no (no predictions or certainty) |
| 2026-12-02 | Check A: our archetype labels against the released labels | all 12,406 | partly: archetype labels for every row were computed and compared, but not against prediction errors or certainty |
| 2026-12-02 | Check B: true-positive share per archetype per class | development fold (index mod 5 = 0), 2,482 | no |
| 2026-12-02 | Discriminating-power check: 102 errors; AUROC of negative neighbour count 0.899, of negative certainty 0.957, difference minus 0.058 (95% interval minus 0.102 to minus 0.018, 2,000 resamples, seed 0) | development fold, 2,482 | no |
| 2026-12-02 | Validation accuracy per class (`cif10_val_cls_acc.csv`), read while checking whether Table 2 can be rebuilt | 10 classes | no |

The direction of the hypothesis was written after the development-fold check above, which already favoured certainty. That check is not the evaluation; it is disclosed here because it informed the expected direction.
