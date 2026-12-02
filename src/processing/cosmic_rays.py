import numpy as np


def rolling_median(y, half_window=2):

    y = np.asarray(
        y,
        dtype=float
    )

    result = np.empty_like(y)

    for index in range(len(y)):

        start = max(
            0,
            index - half_window
        )

        stop = min(
            len(y),
            index + half_window + 1
        )

        result[index] = np.median(
            y[start:stop]
        )

    return result


def detect_cosmic_rays(
    intensity,
    threshold=8.0,
    half_window=2
):

    y = np.asarray(
        intensity,
        dtype=float
    )

    local_median = rolling_median(
        y,
        half_window=half_window
    )

    residual = (
        y - local_median
    )

    median_residual = np.median(
        residual
    )

    mad = np.median(
        np.abs(
            residual - median_residual
        )
    )

    if mad == 0:

        return np.array(
            [],
            dtype=int
        )

    robust_sigma = (
        1.4826 * mad
    )

    candidate_mask = (
        residual
        > threshold * robust_sigma
    )

    candidate_indices = np.where(
        candidate_mask
    )[0]

    return candidate_indices


def replace_cosmic_ray(
    intensity,
    index,
    half_window=2
):

    y = np.asarray(
        intensity,
        dtype=float
    ).copy()

    start = max(
        0,
        index - half_window
    )

    stop = min(
        len(y),
        index + half_window + 1
    )

    neighbor_indices = [
        i
        for i in range(start, stop)
        if i != index
    ]

    if not neighbor_indices:

        return y

    replacement = np.median(
        y[neighbor_indices]
    )

    y[index] = replacement

    return y


def replace_selected_cosmic_rays(
    intensity,
    indices,
    half_window=2
):

    cleaned = np.asarray(
        intensity,
        dtype=float
    ).copy()

    for index in indices:

        cleaned = replace_cosmic_ray(
            cleaned,
            int(index),
            half_window=half_window
        )

    return cleaned
