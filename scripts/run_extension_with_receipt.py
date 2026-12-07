"""Runs the sealed endpoint runner once and keeps a gzip receipt of the call. Not sealed; it only wraps the sealed runner."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import run_with_receipt  # noqa: E402

run_dir = os.path.join(PKG, "results", "runs", sys.argv[1] if len(sys.argv) > 1 else "endpoint-1")
receipts = os.path.join(run_dir, "receipts")
os.makedirs(receipts, exist_ok=True)
emb = os.path.join(PKG, "private", "code-xai", "data", "CE_cifar10_train.csv")
cmd = [os.path.join(PKG, "environment", ".venv", "bin", "python"), os.path.join(PKG, "scripts", "run_endpoint.py"), run_dir]
rec = run_with_receipt(cmd, os.path.join(receipts, "run_endpoint.json.gz"), cwd=PKG, timeout=1800, inputs=(emb,))
sys.stdout.write(rec["stdout"])
sys.stderr.write(rec["stderr"])
print(f"returncode={rec['returncode']} seconds={rec['seconds']}")
sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
