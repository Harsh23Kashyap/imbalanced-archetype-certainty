# validate

`validate_endpoint.py <run_dir> <output_json>`: an independent recheck of the primary run, written from PROTOCOL.md and the raw data. It imports only numpy and scikit-learn, recomputes every point value, runs its own bootstrap and rejects planted corruptions. The saved record is `results/endpoint-validation.json` (24 of 24 checks, 7 of 7 corruptions rejected).
