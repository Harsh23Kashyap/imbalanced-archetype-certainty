# scripts

Run from the package folder with `environment/.venv/bin/python`.

- `baseline_replay.py`: compares our archetype labels with the released labels and writes `results/baseline/baseline_replay.json`. Refuses to overwrite.
- `run_endpoint.py [out_dir]`: the sealed primary run (default `results/runs/endpoint-1`). Refuses to start if the seal or the embeddings hash fails, and refuses to overwrite a result.
- `run_extension_with_receipt.py [run_name]`: wraps `run_endpoint.py` and writes a gzip receipt; unsealed.
- `site_cases.py`: picks the 16 example rows for the site and writes `results/site-cases.json`; unsealed.
