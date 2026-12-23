import numpy as np

from scipy import sparse
from scipy.sparse.linalg import spsolve


def asymmetric_least_squares(
    intensity,
    lam=1.0e6,
    p=0.001,
    iterations=10
):
    y = np.asarray(
        intensity,
        dtype=float
    )

    length = len(y)

    if length < 3:
        return np.zeros_like(y)

    difference = sparse.diags(
        [1.0, -2.0, 1.0],
        [0, 1, 2],
        shape=(length - 2, length)
    )

    penalty = (
        float(lam)
        * difference.T
        @ difference
    )

    weights = np.ones(
        length,
        dtype=float
    )

    for _ in range(
        int(iterations)
    ):
        weight_matrix = sparse.spdiags(
            weights,
            0,
            length,
            length
        )

        baseline = spsolve(
            weight_matrix + penalty,
            weights * y
        )

        weights = (
            p * (y > baseline)
            + (1.0 - p) * (y <= baseline)
        )

    return np.asarray(
        baseline,
        dtype=float
    )


def subtract_baseline(
    intensity,
    baseline
):
    y = np.asarray(
        intensity,
        dtype=float
    )

    baseline = np.asarray(
        baseline,
        dtype=float
    )

    if y.shape != baseline.shape:
        raise ValueError(
            "Intensity and baseline must have "
            "the same shape."
        )

    return y - baseline
