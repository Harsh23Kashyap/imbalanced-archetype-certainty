# Neighbour archetypes against softmax certainty on imbalanced CIFAR-10

[Study website](https://harsh23kashyap.github.io/imbalanced-archetype-certainty/)

An independent study of "Understanding imbalanced data: XAI & interpretable ML framework" (Dablain, Bellinger, Krawczyk, Aha, Chawla; Machine Learning 2024, DOI 10.1007/s10994-023-06414-w). The paper labels each training example by how many of its K = 5 nearest neighbours in the network's embedding share its class: safe, border, rare or outlier. This project reproduces those labels from the authors' released data, then measures one narrower question.

## Question

Does the K = 5 same-class neighbour count rank a model's training errors as well as the model's own softmax certainty?

## Finding

On a held-out cohort of 7,443 training rows containing 300 training errors:

- Neighbour count (negative): AUROC 0.879.
- Control, softmax certainty (negative): AUROC 0.952.
- Difference, neighbour count minus certainty: -0.073, 95% paired bootstrap interval -0.099 to -0.046 (2,000 resamples). The interval lies below the preregistered margin of -0.02, so the protocol verdict is "certainty better (hypothesis supported)".
- Within the 7,020 cohort rows labelled safe (106 errors), certainty still separates errors from correct rows with AUROC 0.981.

The protocol text says the cohort has 7,444 rows; the sealed rule (row index mod 5 in 1, 2, 3) gives 7,443. The rule defines the cohort. Details in FINDINGS.md.

## Reproduced, extended, built

- Reproduced (released-output replay): our archetype code matches the released archetype labels on 12,406 of 12,406 rows. On a 2,482-row development slice the safe archetype holds the largest true-positive share in 10 of 10 classes, consistent with the CIFAR-10 panel of Fig. 2.
- Not reproduced: Table 2 (nearest-adversary KLD). It needs validation-set false positives, which the repository does not release.
- Extended and measured: the error-ranking comparison above, sealed in PROTOCOL.md before the run, then checked by an independent validator and a clean rerun.
- Built: a static site (`website/`) that shows example cohort rows with their five neighbours, the certainty of each, the headline numbers from `claims.json` and an export with its own checker.

## Install and run

Needs uv (built with 0.11.31), Python 3.12 (uv installs it), Node for the site (built with Node 24.18.0).

1. Data: clone https://github.com/dd1github/XAI_for_Imbalanced_Learning, check out commit 9496e71972a604c1f09a123367c52bf5daf9d36e and copy its `data/` folder to `private/code-xai/data/`. The sha256 values are in FEASIBILITY.md.
2. Environment: `cd environment && uv sync --frozen`.
3. Tests: `environment/.venv/bin/python -m pytest -q tests` (9 tests).
4. Validator on the saved run: `environment/.venv/bin/python validate/validate_endpoint.py results/runs/endpoint-1 <output.json>`.
5. Rerun into a new folder: `environment/.venv/bin/python -B -I scripts/run_endpoint.py results/runs/<new-name>`, then compare its `result.json` with `results/runs/endpoint-1/result.json`.
6. Site: `cd website && npm ci && npm run build && npm run check`, preview with `npm run preview` (binds 127.0.0.1).

The scripts import two helpers (`open_new`, `check_seal`) from the research toolkit kept beside the projects folder; environment/README.md says what they do.

## Evidence labels

- Archetype labels: released-output replay.
- Primary result: actual local execution, separately implemented local validation, clean rerun.
- Site: locally QA checked (41 of 41 checks), awaiting deployment.
- Table 2: unrun.

## Limits

- One trained model, one training run, CIFAR-10 training rows only. Nothing here covers validation-set errors, the other 4 datasets in the paper or Table 2.
- These are errors on rows the network was trained on, so certainty reflects fit. The comparison may differ on held-out images.
- Rows share neighbours, and the bootstrap ignores that clustering, so the interval is approximate.
- The paper aims to explain where a model errs, not to detect errors. This study does not test whether archetypes help a person understand errors.

## Licenses and credits

Our code is MIT (LICENSE). The authors' repository and its released embeddings are MIT, Copyright (c) 2022 dd1github; the embeddings are not redistributed here. The paper is CC BY 4.0. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of "Understanding imbalanced data: XAI & interpretable ML framework"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
