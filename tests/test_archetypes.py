import json
import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "scripts"))
from src import archetypes as A  # noqa: E402
import run_endpoint as R  # noqa: E402


def test_thresholds_match_paper_k5():
    nc = np.array([0, 1, 2, 3, 4, 5])
    assert A.archetype_from_count(nc).tolist() == [3, 2, 1, 1, 0, 0]


def test_thresholds_scaled_k10():
    nc = np.array([0, 1, 3, 4, 7, 8, 10])
    assert A.archetype_from_count(nc, 10).tolist() == [3, 2, 2, 1, 1, 0, 0]


def test_neighbours_exclude_self_on_separated_clusters():
    feats = np.array([[0.0], [0.1], [0.2], [10.0], [10.1], [10.2]])
    labels = np.array([0, 0, 1, 1, 1, 1])
    ind = A.neighbour_index(feats, k=2)
    assert all(i not in row for i, row in enumerate(ind))
    assert A.same_class_count(labels, ind).tolist() == [1, 1, 0, 2, 2, 2]


def test_auroc_known_values():
    y = np.array([0, 0, 1, 1])
    assert A.auroc(np.array([0.1, 0.2, 0.8, 0.9]), y) == 1.0
    assert A.auroc(np.array([0.9, 0.8, 0.2, 0.1]), y) == 0.0
    assert A.auroc(np.array([1.0, 1.0, 1.0, 1.0]), y) == 0.5


def test_bootstrap_identical_scores_give_zero():
    rng = np.random.default_rng(1)
    s = rng.random(200)
    y = rng.random(200) < 0.2
    point, lo, hi = A.paired_bootstrap(s, s, y, 50, 0)
    assert point == lo == hi == 0.0


def test_verdict_rules():
    assert R.verdict(-0.10, -0.03).startswith("certainty")
    assert R.verdict(0.03, 0.10).startswith("archetype")
    assert R.verdict(-0.015, 0.019) == "tie within margin"
    assert R.verdict(-0.05, 0.01) == "inconclusive"


def test_cohort_excludes_dev_fold():
    errors = np.ones(50, dtype=bool)
    m = R.cohort_mask(50, errors)
    assert not m[np.arange(50) % 5 == 0].any()


def test_runner_refuses_overwrite(tmp_path):
    out = tmp_path / "run"
    out.mkdir()
    (out / "result.json").write_text(json.dumps({"x": 1}))
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        pytest.skip("no seal yet; the seal refusal is covered by test_runner_refuses_without_valid_seal")
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_endpoint.py"), str(out)],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert json.loads((out / "result.json").read_text()) == {"x": 1}


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "PKG", str(tmp_path))
    with pytest.raises(SystemExit) as exc:
        R.main(str(tmp_path / "run"))
    assert "refusing to run" in str(exc.value)
    assert not (tmp_path / "run" / "result.json").exists()
