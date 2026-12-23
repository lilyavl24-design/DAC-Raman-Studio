import numpy as np
from scipy.optimize import least_squares

from processing.peak_analysis import find_peak_candidates
from processing.peak_fitting import gaussian, lorentzian, pseudo_voigt


def detect_candidates(
    x,
    intensity,
    x_min,
    x_max,
    prominence_fraction=0.03,
    minimum_distance=5,
):
    result = find_peak_candidates(
        x=x,
        intensity=intensity,
        x_min=x_min,
        x_max=x_max,
        prominence_fraction=prominence_fraction,
        minimum_distance=minimum_distance,
    )
    candidates = []
    for position, height, prominence in zip(
        result['positions'], result['intensities'], result['prominences']
    ):
        candidates.append(
            {
                'position': float(position),
                'height': float(height),
                'prominence': float(prominence),
                'accepted': True,
                'classification': 'unclassified',
            }
        )
    return candidates


def _prepare_region(x, intensity, x_min, x_max):
    x = np.asarray(x, dtype=float)
    y = np.asarray(intensity, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    x = x[valid]
    y = y[valid]
    region = (x >= float(x_min)) & (x <= float(x_max))
    x = x[region]
    y = y[region]
    if len(x) < 8:
        raise ValueError('Fit region must contain at least 8 data points.')
    order = np.argsort(x)
    return x[order], y[order]


def _component(x, model, amplitude, center, width, eta=0.5):
    if model == 'gaussian':
        return gaussian(x, amplitude, center, width, 0.0)
    if model == 'lorentzian':
        return lorentzian(x, amplitude, center, width, 0.0)
    if model in ('pseudo-voigt', 'pv', 'pseudo voigt'):
        return pseudo_voigt(x, amplitude, center, width, eta, 0.0)
    raise ValueError('Model must be Gaussian, Lorentzian, or Pseudo-Voigt.')


def fit_multiple_peaks(
    x,
    intensity,
    candidates,
    x_min,
    x_max,
    model='pseudo-voigt',
):
    x_fit, y_fit = _prepare_region(x, intensity, x_min, x_max)
    accepted = [item for item in candidates if item.get('accepted', True)]
    if not accepted:
        raise ValueError('No accepted peaks are available to fit.')

    model = model.strip().lower()
    if model in ('pv', 'pseudo voigt'):
        model = 'pseudo-voigt'

    y_min = float(np.min(y_fit))
    y_span = max(float(np.ptp(y_fit)), 1e-9)
    span = max(float(np.ptp(x_fit)), 1e-6)
    typical_width = max(span / max(20.0, len(accepted) * 6.0), 0.5)

    initial = [y_min]
    lower = [y_min - 2.0 * y_span]
    upper = [float(np.max(y_fit)) + 2.0 * y_span]

    for item in accepted:
        center = float(item['position'])
        amplitude = max(float(item.get('prominence', 0.0)), y_span * 0.02)
        initial.extend([amplitude, center, typical_width])
        lower.extend([0.0, max(float(x_min), center - span * 0.08), 1e-4])
        upper.extend([np.inf, min(float(x_max), center + span * 0.08), span * 0.35])
        if model == 'pseudo-voigt':
            initial.append(0.5)
            lower.append(0.0)
            upper.append(1.0)

    def unpack(parameters):
        offset = parameters[0]
        components = []
        cursor = 1
        for item in accepted:
            amplitude = parameters[cursor]
            center = parameters[cursor + 1]
            width = parameters[cursor + 2]
            cursor += 3
            eta = 0.5
            if model == 'pseudo-voigt':
                eta = parameters[cursor]
                cursor += 1
            components.append((item, amplitude, center, width, eta))
        return offset, components

    def calculate(parameters):
        offset, components = unpack(parameters)
        total = np.full_like(x_fit, offset, dtype=float)
        for _, amplitude, center, width, eta in components:
            total += _component(x_fit, model, amplitude, center, width, eta)
        return total

    solution = least_squares(
        lambda parameters: calculate(parameters) - y_fit,
        x0=np.asarray(initial, dtype=float),
        bounds=(np.asarray(lower, dtype=float), np.asarray(upper, dtype=float)),
        max_nfev=50000,
    )

    total_fit = calculate(solution.x)
    residuals = y_fit - total_fit
    offset, components = unpack(solution.x)

    fitted_peaks = []
    component_curves = []
    for source, amplitude, center, width, eta in components:
        curve = _component(x_fit, model, amplitude, center, width, eta)
        component_curves.append(curve)
        if model == 'gaussian':
            fwhm = 2.0 * np.sqrt(2.0 * np.log(2.0)) * abs(width)
        elif model == 'lorentzian':
            fwhm = 2.0 * abs(width)
        else:
            fwhm = 2.0 * np.sqrt(2.0 * np.log(2.0)) * abs(width)

        area = float(
            np.trapezoid(
                curve,
                x_fit
            )
        )
        fitted_peaks.append(
            {
                'center': float(center),
                'fwhm': float(fwhm),
                'height': float(amplitude),
                'area': area,
                'eta': float(eta) if model == 'pseudo-voigt' else None,
                'classification': source.get('classification', 'unclassified'),
                'source_position': float(source['position']),
            }
        )

    fitted_peaks.sort(key=lambda peak: peak['center'])
    return {
        'model': model,
        'offset': float(offset),
        'x': x_fit,
        'y': y_fit,
        'fit_y': total_fit,
        'residuals': residuals,
        'components': component_curves,
        'peaks': fitted_peaks,
        'cost': float(solution.cost),
        'success': bool(solution.success),
        'message': solution.message,
    }
