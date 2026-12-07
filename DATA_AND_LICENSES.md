# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | this project | MIT (LICENSE) | yes |
| Released CIFAR-10 embeddings `CE_cifar10_train.csv` and archetype labels `CE_cif_trn_NNB.csv` | https://github.com/dd1github/XAI_for_Imbalanced_Learning, commit 9496e71972a604c1f09a123367c52bf5daf9d36e | MIT, Copyright (c) 2022 dd1github | private only; fetch from the repository (sha256 in FEASIBILITY.md) |
| CIFAR-10 (the images behind the embeddings) | https://www.cs.toronto.edu/~kriz/cifar.html | as published by its authors | no images used or shipped |
| Paper | DOI 10.1007/s10994-023-06414-w | CC BY 4.0 | cited, not redistributed |
| `website/public/data.json` | derived by `website/build/project_data.py` from claims.json, results/site-cases.json and the validated endpoint result | MIT (ours); 16 example rows derived from the MIT embeddings | yes |
| Python packages (numpy, pandas, scipy, scikit-learn, pytest) | PyPI, pinned in environment/uv.lock | BSD-3-Clause or MIT per package | not vendored |
| Site tooling (vite, typescript) | npm, pinned in website/package-lock.json | MIT and Apache-2.0 per package | not vendored |
