import numpy as np

from scipy.signal import find_peaks


def empty_peak_result():

    return {
        "positions": np.array(
            [],
            dtype=float
        ),
        "intensities": np.array(
            [],
            dtype=float
        ),
        "prominences": np.array(
            [],
            dtype=float
        ),
    }


def find_peak_candidates(
    x,
    intensity,
    x_min,
    x_max,
    prominence_fraction=0.03,
    minimum_distance=5
):

    x = np.asarray(
        x,
        dtype=float
    )

    y = np.asarray(
        intensity,
        dtype=float
    )

    valid = (
        np.isfinite(x)
        & np.isfinite(y)
    )

    x = x[valid]
    y = y[valid]

    region = (
        (x >= float(x_min))
        & (x <= float(x_max))
    )

    x_region = x[region]
    y_region = y[region]

    if len(x_region) < 3:
        return empty_peak_result()

    intensity_range = (
        np.max(y_region)
        - np.min(y_region)
    )

    if intensity_range <= 0:
        return empty_peak_result()

    minimum_prominence = (
        float(prominence_fraction)
        * intensity_range
    )

    indices, properties = find_peaks(
        y_region,
        prominence=minimum_prominence,
        distance=int(minimum_distance)
    )

    return {
        "positions": x_region[
            indices
        ],
        "intensities": y_region[
            indices
        ],
        "prominences": properties[
            "prominences"
        ],
    }


def strongest_peak_in_window(
    x,
    intensity,
    x_min,
    x_max,
    prominence_fraction=0.03,
    minimum_distance=5
):
    candidates = find_peak_candidates(
        x=x,
        intensity=intensity,
        x_min=x_min,
        x_max=x_max,
        prominence_fraction=prominence_fraction,
        minimum_distance=minimum_distance
    )

    positions = candidates["positions"]
    prominences = candidates["prominences"]
    intensities = candidates["intensities"]

    if len(positions) == 0:
        return None

    strongest_index = int(
        np.argmax(prominences)
    )

    return {
        "position": float(
            positions[strongest_index]
        ),
        "intensity": float(
            intensities[strongest_index]
        ),
        "prominence": float(
            prominences[strongest_index]
        ),
    }


def track_peak_across_datasets(
    datasets,
    x_min,
    x_max,
    prominence_fraction=0.03,
    minimum_distance=5
):
    tracked_results = []

    for dataset in datasets:

        pressure = dataset.get(
            "pressure"
        )

        if pressure is None:
            continue

        peak = strongest_peak_in_window(
            x=dataset["x"],
            intensity=dataset["intensity"],
            x_min=x_min,
            x_max=x_max,
            prominence_fraction=prominence_fraction,
            minimum_distance=minimum_distance
        )

        if peak is None:
            continue

        result = {
            "filepath": dataset["filepath"],
            "filename": dataset["filename"],
            "pressure": float(pressure),
            "pressure_point": dataset.get(
                "pressure_point"
            ),
            "stage": dataset.get(
                "stage",
                "unknown"
            ),
            "position": peak["position"],
            "intensity": peak["intensity"],
            "prominence": peak["prominence"],
        }

        tracked_results.append(
            result
        )

    tracked_results.sort(
        key=lambda result: result["pressure"]
    )

    return tracked_results
