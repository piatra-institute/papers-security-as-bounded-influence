"""Accumulation of a weak binary signal under Gaussian noise.

Readings Y_i = s*a + Z_i with s in {-1,+1} equally likely and Z Gaussian with
marginal variance sigma^2. The best decision between the two means has accuracy
Phi(a * sqrt(1' Sigma^{-1} 1)) (half the Mahalanobis distance between the means).

  independent noise:            1' Sigma^{-1} 1 = n / sigma^2
  equicorrelated (rho):         1' Sigma^{-1} 1 = n / (sigma^2 (1 + (n-1) rho))
  stationary AR(1) (phi):       1' Sigma^{-1} 1 = ((n-2)(1-phi) + 2) / (sigma^2 (1+phi))
"""

from __future__ import annotations

import math

import numpy as np
from scipy.stats import norm


def info_independent(n: float) -> float:
    return float(n)


def info_equicorrelated(n: float, rho: float) -> float:
    return n / (1.0 + (n - 1.0) * rho)


def info_ar1(n: float, phi: float) -> float:
    return ((n - 2.0) * (1.0 - phi) + 2.0) / (1.0 + phi)


def accuracy(snr: float, info: float) -> float:
    return float(norm.cdf(snr * math.sqrt(info)))


def ceiling_equicorrelated(snr: float, rho: float) -> float:
    """Accuracy as n grows without bound."""
    if rho == 0:
        return 1.0
    return float(norm.cdf(snr / math.sqrt(rho)))


def samples_needed_independent(snr: float, target: float) -> int:
    z = norm.ppf(target)
    return int(math.ceil((z / snr) ** 2 - 1e-9))


def samples_needed_equicorrelated(snr: float, target: float, rho: float) -> int | None:
    """Smallest n with accuracy >= target, or None if unreachable."""
    z = norm.ppf(target)
    need = (z / snr) ** 2  # required value of n / (1 + (n-1) rho)
    if rho == 0:
        return int(math.ceil(need - 1e-9))
    # n / (1 + (n-1) rho) >= need  <=>  n (1 - need*rho) >= need (1 - rho)
    if need * rho >= 1.0:
        return None
    return int(math.ceil(need * (1.0 - rho) / (1.0 - need * rho) - 1e-9))


def samples_needed_ar1(snr: float, target: float, phi: float) -> int:
    z = norm.ppf(target)
    need = (z / snr) ** 2
    n = 2.0 + (need * (1.0 + phi) - 2.0) / (1.0 - phi)
    return max(1, int(math.ceil(n - 1e-9)))


def critical_correlation(snr: float, target: float) -> float:
    """Equicorrelation above which `target` accuracy is unreachable for any n."""
    z = norm.ppf(target)
    return (snr / z) ** 2


def monte_carlo(snr: float, n: int, trials: int, seed: int, rho: float = 0.0, phi: float = 0.0) -> float:
    """Simulate full reading vectors and apply the optimal linear rule.

    Equicorrelated noise: Z_i = sqrt(rho) W + sqrt(1-rho) E_i.
    AR(1) noise: stationary with unit variance.
    The decision statistic is the GLS weight vector Sigma^{-1} 1 applied to Y.
    """
    rng = np.random.default_rng(seed)
    s = rng.choice([-1.0, 1.0], size=trials)
    if phi == 0.0:
        common = rng.standard_normal(trials)[:, None]
        indiv = rng.standard_normal((trials, n))
        Z = math.sqrt(rho) * common + math.sqrt(1.0 - rho) * indiv
        w = np.ones(n)
    else:
        eps = rng.standard_normal((trials, n))
        Z = np.empty((trials, n))
        Z[:, 0] = eps[:, 0]
        c = math.sqrt(1.0 - phi * phi)
        for i in range(1, n):
            Z[:, i] = phi * Z[:, i - 1] + c * eps[:, i]
        # Sigma^{-1} 1 for AR(1), up to a positive factor
        w = np.full(n, 1.0 - phi)
        w[0] = w[-1] = 1.0
    Y = s[:, None] * snr + Z
    stat = Y @ w
    return float(np.mean(np.sign(stat) == s))


def run(seed: int = 20261213):
    snr = 0.01
    ns = [1, 10, 100, 1000, 10_000, 100_000]
    rhos = [0.0, 1e-5, 1e-4, 1e-3]
    curves = {
        f"rho={r:g}": {str(n): accuracy(snr, info_equicorrelated(n, r)) for n in ns} for r in rhos
    }
    targets = [0.75, 0.9, 0.99]
    rho_grid = [0.0, 1e-6, 1e-5, 3e-5, 1e-4, 1e-3]
    needed_equi = {
        f"{t:g}": {f"{r:g}": samples_needed_equicorrelated(snr, t, r) for r in rho_grid} for t in targets
    }
    phis = [0.0, 0.5, 0.9, 0.99]
    needed_ar1 = {f"{t:g}": {f"{p:g}": samples_needed_ar1(snr, t, p) for p in phis} for t in targets}
    ceilings = {f"{r:g}": ceiling_equicorrelated(snr, r) for r in [1e-5, 1e-4, 1e-3, 1e-2]}
    critical = {f"{t:g}": critical_correlation(snr, t) for t in targets}

    # Monte Carlo check of the closed forms at a larger signal, where effects are visible.
    mc = []
    trials = 40_000
    for k, (snr_mc, n, rho, phi) in enumerate(
        [(0.1, 100, 0.0, 0.0), (0.1, 100, 0.05, 0.0), (0.1, 100, 0.0, 0.5), (0.1, 100, 0.0, 0.9), (0.2, 25, 0.2, 0.0)]
    ):
        info = info_ar1(n, phi) if phi else info_equicorrelated(n, rho)
        exact = accuracy(snr_mc, info)
        sim = monte_carlo(snr_mc, n, trials, seed + k, rho=rho, phi=phi)
        se = math.sqrt(exact * (1 - exact) / trials)
        mc.append({"snr": snr_mc, "n": n, "rho": rho, "phi": phi, "exact": exact, "simulated": sim, "se": se, "z": (sim - exact) / se})
    max_abs_z = max(abs(r["z"]) for r in mc)

    # Dense curves for the figure.
    grid = np.unique(np.round(np.logspace(0, 6, 121)).astype(int))
    dense = {f"{r:g}": [accuracy(snr, info_equicorrelated(float(n), r)) for n in grid] for r in rhos}
    return {
        "snr": snr,
        "accuracy_one_reading": accuracy(snr, 1.0),
        "accuracy_10000_independent": accuracy(snr, info_independent(10_000)),
        "curves": curves,
        "samples_needed_independent": {f"{t:g}": samples_needed_independent(snr, t) for t in targets},
        "samples_needed_equicorrelated": needed_equi,
        "samples_needed_ar1": needed_ar1,
        "ceiling_equicorrelated": ceilings,
        "critical_correlation": critical,
        "monte_carlo": {"trials": trials, "checks": mc, "max_abs_z": max_abs_z},
        "_dense": {"n": grid.tolist(), "acc": dense},
    }
