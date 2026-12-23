import numpy as np
from scipy.signal import savgol_filter

from processing.peak_fitting import fit_peak


def _valid_odd_window(requested, data_length, polyorder):
    if data_length <= polyorder + 2:
        return None

    window = int(requested)
    if window % 2 == 0:
        window += 1

    maximum = data_length if data_length % 2 == 1 else data_length - 1
    window = min(window, maximum)
    minimum = polyorder + 2
    if minimum % 2 == 0:
        minimum += 1
    window = max(window, minimum)

    if window > maximum:
        return None
    return window


def local_linear_baseline(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if len(x) < 2:
        return np.zeros_like(y)

    denominator = x[-1] - x[0]
    if denominator == 0:
        return np.full_like(y, y[0])

    fraction = (x - x[0]) / denominator
    return y[0] + fraction * (y[-1] - y[0])


def prepare_detection_window(
    x,
    intensity,
    low_bound,
    high_bound,
    subtract_local_baseline=True,
    smooth=True,
    savgol_window=21,
    polyorder=3,
):
    x = np.asarray(x, dtype=float)
    y = np.asarray(intensity, dtype=float)

    valid = np.isfinite(x) & np.isfinite(y)
    x = x[valid]
    y = y[valid]

    region = (x >= float(low_bound)) & (x <= float(high_bound))
    x_region = x[region]
    y_region = y[region]

    if len(x_region) < 3:
        return None

    baseline = np.zeros_like(y_region)
    detection_y = y_region.copy()

    if subtract_local_baseline:
        baseline = local_linear_baseline(x_region, y_region)
        detection_y = detection_y - baseline

    smoothed = detection_y.copy()
    if smooth:
        window = _valid_odd_window(savgol_window, len(smoothed), polyorder)
        if window is not None:
            smoothed = savgol_filter(
                smoothed,
                window_length=window,
                polyorder=int(polyorder),
                mode='interp',
            )

    peak_index = int(np.argmax(smoothed))

    return {
        'x': x_region,
        'raw_y': y_region,
        'baseline': baseline,
        'corrected_y': detection_y,
        'smoothed_y': smoothed,
        'detected_position': float(x_region[peak_index]),
        'detected_intensity': float(y_region[peak_index]),
        'detected_index': peak_index,
    }


def track_peak_sequentially(
    datasets,
    initial_position,
    left_window=20.0,
    right_window=40.0,
    subtract_local_baseline=True,
    smooth=True,
    savgol_window=21,
    polyorder=3,
    fit_model='pseudo-voigt',
    fit_half_width=20.0,
    use_fitted_center=True,
):
    current_position = float(initial_position)
    results = []

    ordered = sorted(
        datasets,
        key=lambda item: (
            float(item['pressure'])
            if item.get('pressure') is not None
            else float('inf')
        ),
    )

    for dataset in ordered:
        pressure = dataset.get('pressure')
        if pressure is None:
            continue

        low_bound = current_position - float(left_window)
        high_bound = current_position + float(right_window)

        prepared = prepare_detection_window(
            x=dataset['x'],
            intensity=dataset['intensity'],
            low_bound=low_bound,
            high_bound=high_bound,
            subtract_local_baseline=subtract_local_baseline,
            smooth=smooth,
            savgol_window=savgol_window,
            polyorder=polyorder,
        )

        if prepared is None:
            results.append(
                {
                    'filepath': dataset['filepath'],
                    'filename': dataset['filename'],
                    'pressure': float(pressure),
                    'pressure_point': dataset.get('pressure_point'),
                    'stage': dataset.get('stage', 'unknown'),
                    'success': False,
                    'reason': 'No data in search window',
                    'search_low': low_bound,
                    'search_high': high_bound,
                }
            )
            continue

        detected_position = prepared['detected_position']
        center = detected_position
        center_error = float('nan')
        fwhm = float('nan')
        fit_success = False
        fit_result = None

        if use_fitted_center:
            fit_low = max(low_bound, detected_position - float(fit_half_width))
            fit_high = min(high_bound, detected_position + float(fit_half_width))

            try:
                fit_result = fit_peak(
                    x=prepared['x'],
                    intensity=prepared['corrected_y'],
                    x_min=fit_low,
                    x_max=fit_high,
                    model=fit_model,
                    initial_center=detected_position,
                )
                center = float(fit_result['center'])
                center_error = float(fit_result['center_error'])
                fwhm = float(fit_result['fwhm'])
                fit_success = True
            except Exception:
                center = detected_position

        current_position = center

        results.append(
            {
                'filepath': dataset['filepath'],
                'filename': dataset['filename'],
                'pressure': float(pressure),
                'pressure_point': dataset.get('pressure_point'),
                'stage': dataset.get('stage', 'unknown'),
                'success': True,
                'detected_position': detected_position,
                'center': center,
                'center_error': center_error,
                'fwhm': fwhm,
                'fit_model': fit_model if fit_success else 'detected maximum',
                'fit_success': fit_success,
                'search_low': low_bound,
                'search_high': high_bound,
                'preview_x': prepared['x'],
                'preview_raw_y': prepared['raw_y'],
                'preview_baseline': prepared['baseline'],
                'preview_corrected_y': prepared['corrected_y'],
                'preview_smoothed_y': prepared['smoothed_y'],
                'fit_x': fit_result['x'] if fit_result is not None else None,
                'fit_y': fit_result['fit_y'] if fit_result is not None else None,
            }
        )

    return results
