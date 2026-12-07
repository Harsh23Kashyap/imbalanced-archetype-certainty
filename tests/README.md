# tests

`test_archetypes.py`: 9 pytest tests covering the K = 5 and K = 10 archetype thresholds, self-exclusion in the neighbour search, AUROC on known values, the bootstrap on identical scores, the verdict rules, the cohort rule (development fold excluded) and the sealed runner's refusal to overwrite or to run without a valid seal. Run `environment/.venv/bin/python -m pytest -q tests` from the package folder.
