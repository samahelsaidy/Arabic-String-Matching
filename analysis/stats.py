"""Statistical helpers (named stats.py so it does not shadow Python's `statistics`)."""
import itertools

import numpy as np
from scipy.stats import rankdata, wilcoxon


def gmean(values):
    return float(np.exp(np.mean(np.log(np.asarray(values, float)))))


def holm(p_values):
    p = np.asarray(p_values, float)
    adjusted, running = np.empty_like(p), 0.0
    for rank, i in enumerate(np.argsort(p)):
        running = max(running, (len(p) - rank) * p[i])
        adjusted[i] = min(1.0, running)
    return adjusted


def paired(a, b, rng):
    """Ratio a/b on the same instances: geometric mean, bootstrap 95% CI, Wilcoxon p, rank-biserial."""
    diff = np.log(np.asarray(a, float)) - np.log(np.asarray(b, float))
    boot = np.exp(rng.choice(diff, (5000, len(diff))).mean(axis=1))
    p = float(wilcoxon(diff).pvalue) if len(diff) > 1 and np.any(diff) else 1.0
    r = rankdata(np.abs(diff))
    rb = float((r[diff > 0].sum() - r[diff < 0].sum()) / r.sum())
    return dict(n=len(diff), ratio=float(np.exp(diff.mean())), lo=float(np.quantile(boot, .025)),
                hi=float(np.quantile(boot, .975)), p=p, rank_biserial=rb)


def permutation(x, y):
    """Exact two-sided permutation test on the difference of mean logs (unpaired)."""
    x, y = np.log(x), np.log(y)
    z = np.concatenate([x, y])
    observed = abs(x.mean() - y.mean())
    hits = total = 0
    for chosen in itertools.combinations(range(len(z)), len(x)):
        mask = np.zeros(len(z), bool)
        mask[list(chosen)] = True
        hits += abs(z[mask].mean() - z[~mask].mean()) >= observed - 1e-12
        total += 1
    return dict(ratio=float(np.exp(x.mean() - y.mean())), p=hits / total)
