# Feasibility

Checked 2026-12-02 on an Apple silicon Mac (darwin 25.6.0), CPU only.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 chosen by uv.
- Pinned in `environment/pyproject.toml`, resolved in `environment/uv.lock` (16 packages, sha256 785bc618...e7b7): numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5. No PyTorch: no model is loaded or trained.

## Install commands used

```
cd environment
uv lock
uv sync
.venv/bin/python -c "import numpy, pandas, sklearn, scipy"
```

## Inputs

All from https://github.com/dd1github/XAI_for_Imbalanced_Learning at commit 9496e71972a604c1f09a123367c52bf5daf9d36e (MIT), kept under `private/code-xai/`:

| File | Rows | sha256 |
|---|---|---|
| `data/CE_cifar10_train.csv` (embeddings, labels, predictions, certainty) | 12,406 | 81fa454bcb129d38f54e74d74480e526182a4ea1f66b0e360542f25d8dc206bd |
| `data/CE_cif_trn_NNB.csv` (released archetype output) | 12,406 | 6a3ed3ad5a73f11625127d57975f28eba838b59378c0d0a9a86e787301b9e16a |
| `data/cif10_val_cls_acc.csv` (validation accuracy per class) | 10 | 6cfdbd21ba2ba891ed0cc2b97723ad9754f1bce9d51759c3770e68f9f6a5549d |
| `arch_NNB.py` (reference labelling code) | | 2833a1c9cbf58044be49499ba7cedbe970e935ac14dbd009c184d5fd4ad31b86 |

The pre-trained model on Google Drive and CIFAR-10 images were not downloaded; neither is needed.

## Preflight

- `pytest tests`: 8 passed, 1 skipped (the overwrite test skips until the seal exists) before the seal.
- Baseline replay through `prt heavy`: finished in under a minute of wall time (the log has no timer; this is an observation, not a measurement).
- Compute fit: the endpoint is 2 neighbour searches on 12,406 x 64 floats and 2,000 bootstrap resamples, expected in under 2 minutes on this CPU (estimate, not measured).
- Disk: `environment/.venv` is 216 MB; it is rebuilt from the lockfile and is not part of any release.
