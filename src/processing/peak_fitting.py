import numpy as np
from scipy.optimize import curve_fit


def gaussian(x, amplitude, center, sigma, offset):
    sigma = max(abs(float(sigma)), 1e-12)
    return offset + amplitude * np.exp(-0.5 * ((x - center) / sigma) ** 2)


def lorentzian(x, amplitude, center, gamma, offset):
    gamma = max(abs(float(gamma)), 1e-12)
    return offset + amplitude * (gamma ** 2) / ((x - center) ** 2 + gamma ** 2)


def pseudo_voigt(x, amplitude, center, sigma, eta, offset):
    sigma = max(abs(float(sigma)), 1e-12)
    eta = float(np.clip(eta, 0.0, 1.0))
    gaussian_part = np.exp(-0.5 * ((x - center) / sigma) ** 2)
    gamma = sigma * np.sqrt(2.0 * np.log(2.0))
    lorentzian_part = (gamma ** 2) / ((x - center) ** 2 + gamma ** 2)
    return offset + amplitude * (
        (1.0 - eta) * gaussian_part + eta * lorentzian_part
    )


def _prepare_region(x, intensity, x_min, x_max):
    x = np.asarray(x, dtype=float)
    y = np.asarray(intensity, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    x = x[valid]
    y = y[valid]
    region = (x >= float(x_min)) & (x <= float(x_max))
    x = x[region]
    y = y[region]
    if len(x) < 5:
        raise ValueError("Fit window must contain at least 5 data points.")
    order = np.argsort(x)
    return x[order], y[order]


def _initial_values(x, y, initial_center=None):
    offset = float(np.min(y))
    amplitude = float(np.max(y) - offset)
    if amplitude <= 0:
        amplitude = 1.0
    if initial_center is None:
        center = float(x[int(np.argmax(y))])
    else:
        center = float(initial_center)
    width_guess = max(float(np.ptp(x)) / 10.0, 0.5)
    return amplitude, center, width_guess, offset


def fit_peak(x, intensity, x_min, x_max, model="pseudo-voigt", initial_center=None):
    x_fit, y_fit = _prepare_region(x, intensity, x_min, x_max)
    amplitude, center, width_guess, offset = _initial_values(
        x_fit, y_fit, initial_center
    )
    span = max(float(np.ptp(x_fit)), 1e-6)
    y_span = max(float(np.ptp(y_fit)), 1e-6)
    lower_offset = float(np.min(y_fit) - 2.0 * y_span)
    upper_offset = float(np.max(y_fit) + 2.0 * y_span)
    model_key = model.strip().lower()

    if model_key == "gaussian":
        function = gaussian
        p0 = [amplitude, center, width_guess, offset]
        bounds = (
            [0.0, float(np.min(x_fit)), 1e-6, lower_offset],
            [np.inf, float(np.max(x_fit)), span, upper_offset],
        )
        names = ["amplitude", "center", "sigma", "offset"]
    elif model_key == "lorentzian":
        function = lorentzian
        p0 = [amplitude, center, width_guess, offset]
        bounds = (
            [0.0, float(np.min(x_fit)), 1e-6, lower_offset],
            [np.inf, float(np.max(x_fit)), span, upper_offset],
        )
        names = ["amplitude", "center", "gamma", "offset"]
    elif model_key in ("pseudo-voigt", "pseudo voigt", "pv"):
        function = pseudo_voigt
        p0 = [amplitude, center, width_guess, 0.5, offset]
        bounds = (
            [0.0, float(np.min(x_fit)), 1e-6, 0.0, lower_offset],
            [np.inf, float(np.max(x_fit)), span, 1.0, upper_offset],
        )
        names = ["amplitude", "center", "sigma", "eta", "offset"]
        model_key = "pseudo-voigt"
    else:
        raise ValueError("Model must be Gaussian, Lorentzian, or Pseudo-Voigt.")

    parameters, covariance = curve_fit(
        function,
        x_fit,
        y_fit,
        p0=p0,
        bounds=bounds,
        maxfev=30000,
    )
    fitted_y = function(x_fit, *parameters)
    residuals = y_fit - fitted_y
    parameter_errors = np.sqrt(np.clip(np.diag(covariance), 0.0, np.inf))
    result = dict(zip(names, [float(value) for value in parameters]))
    errors = dict(zip(names, [float(value) for value in parameter_errors]))

    if model_key == "gaussian":
        fwhm = 2.0 * np.sqrt(2.0 * np.log(2.0)) * abs(result["sigma"])
    elif model_key == "lorentzian":
        fwhm = 2.0 * abs(result["gamma"])
    else:
        fwhm = 2.0 * np.sqrt(2.0 * np.log(2.0)) * abs(result["sigma"])

    return {
        "model": model_key,
        "parameters": result,
        "errors": errors,
        "center": result["center"],
        "center_error": errors.get("center", float("nan")),
        "fwhm": float(fwhm),
        "x": x_fit,
        "y": y_fit,
        "fit_y": fitted_y,
        "residuals": residuals,
    }
