# Environment

Fresh machine setup (macOS or Linux, no GPU needed):

1. Install uv (https://docs.astral.sh/uv/). This package was built with uv 0.11.31.
2. From this folder run `uv sync --frozen`. It reads `uv.lock` and creates `.venv` with Python 3.12 and the pinned numpy, pandas, scipy, scikit-learn and pytest.
3. Put the authors' released data files in `private/code-xai/data/` at the package root: clone https://github.com/dd1github/XAI_for_Imbalanced_Learning, check out commit 9496e71972a604c1f09a123367c52bf5daf9d36e, and copy its `data/` folder. Check the sha256 values listed in `FEASIBILITY.md`.
4. Run the tests: `.venv/bin/python -m pytest -q ../tests`.
5. Baseline replay: `.venv/bin/python ../scripts/baseline_replay.py`. It refuses to overwrite an existing `results/baseline/baseline_replay.json`.
6. Endpoint: `.venv/bin/python ../scripts/run_endpoint.py`. It refuses to start unless `results/freeze.json` exists and every sealed file still matches its hash.

The scripts import `prt.integrity` from the research toolkit folder next to the projects folder. On a machine without it, the two functions used (`open_new`, `check_seal`) are a few lines each and would need to be supplied.
