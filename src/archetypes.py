"""Class archetypes from feature embeddings (Dablain et al., Machine Learning 2024, Sect. 3.2) and the error-prediction endpoint."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.neighbors import NearestNeighbors

SAFE, BORDER, RARE, OUTLIER = 0, 1, 2, 3
NAMES = ("safe", "border", "rare", "outlier")


def load_embeddings(path):
    x = pd.read_csv(path).to_numpy()
    return x[:, 0].astype(int), x[:, 1].astype(int), x[:, 2].astype(float), x[:, 3:].astype(float)


def neighbour_index(feats, k=5, metric="minkowski"):
    # Upstream drops column 0 as the self match rather than removing the row's own index; kept for parity.
    nn = NearestNeighbors(n_neighbors=k + 1, metric=metric).fit(feats)
    _, ind = nn.kneighbors(feats)
    return ind[:, 1:]


def same_class_count(labels, ind):
    return (labels[ind] == labels[:, None]).sum(axis=1)


def archetype_from_count(nc, k=5):
    if k != 5:
        # Thresholds scaled by K: safe >= 0.8K, border >= 0.4K, rare >= 1.
        safe_min, border_min = int(np.ceil(0.8 * k)), int(np.ceil(0.4 * k))
    else:
        safe_min, border_min = 4, 2
    cats = np.full(nc.shape, OUTLIER)
    cats[nc >= 1] = RARE
    cats[nc >= border_min] = BORDER
    cats[nc >= safe_min] = SAFE
    return cats


def dev_mask(n):
    return np.arange(n) % 5 == 0


def tp_share(labels, preds, cats, mask, num_cls=10):
    """Per class, the share of correctly predicted rows that fall in each archetype; rows of shares sum to 1."""
    out, counts = np.zeros((num_cls, 4)), np.zeros(num_cls, dtype=int)
    for c in range(num_cls):
        sel = mask & (labels == c) & (preds == c)
        counts[c] = sel.sum()
        if counts[c]:
            out[c] = np.bincount(cats[sel], minlength=4) / counts[c]
    return out, counts


def auroc(score, positive):
    """Mann-Whitney AUROC with mid-ranks for ties; higher score should mean positive."""
    positive = np.asarray(positive, dtype=bool)
    n1, n0 = positive.sum(), (~positive).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = rankdata(score)
    return float((r[positive].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def paired_bootstrap(score_a, score_b, positive, reps, seed):
    """AUROC(a) minus AUROC(b) on the same rows, with a percentile 95% interval over row resamples stratified by class of outcome."""
    rng = np.random.default_rng(seed)
    positive = np.asarray(positive, dtype=bool)
    pos, neg = np.flatnonzero(positive), np.flatnonzero(~positive)
    point = auroc(score_a, positive) - auroc(score_b, positive)
    diffs = np.empty(reps)
    for i in range(reps):
        idx = np.concatenate([rng.choice(pos, pos.size), rng.choice(neg, neg.size)])
        diffs[i] = auroc(score_a[idx], positive[idx]) - auroc(score_b[idx], positive[idx])
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return point, float(lo), float(hi)
