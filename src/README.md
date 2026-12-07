# src

`archetypes.py`: loads the released embeddings, finds the K = 5 nearest neighbours with scikit-learn, counts same-class neighbours, maps the count to safe, border, rare or outlier, and computes AUROC. Imported by `scripts/` and `tests/`; it has no command line. This file is sealed in `results/freeze.json`.
