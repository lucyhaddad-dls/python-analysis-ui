"""
list of WIP routines in different branches of the toolbox.
"""

"""
Data processing required to be ran fitting is done.
"""

import numpy as np
from xas_toolbox.utils.maths.interpolate import interpolate_with_bounds
import logging
from xas_toolbox.utils.typing import _Array1dFloat, _ArrayNdFloat, _Array1d, _ArrayNd
from typing import Literal
from numpy.linalg import lstsq


logger = logging.getLogger(__name__)

def shift_to_iref(
    x: _Array1dFloat | _ArrayNdFloat | list[_Array1dFloat], delta_e: float | np.ndarray
) -> _Array1dFloat | _ArrayNdFloat | list[_Array1dFloat]:
    """
    Shift `x` array/list of arrays by `delta_e` values.
    """
    if isinstance(x, np.ndarray):
        out: _Array1dFloat | _ArrayNdFloat = np.empty_like(x)
        if x.ndim == 1:
            out = x + delta_e
        else:
            for m in range(x.shape[0]):
                out[m, :] = x[m, :] + delta_e[m]  # type: ignore
        return out
    else:
        out2: list[_Array1dFloat] = []
        for i in range(len(x)):
            out2.append(x[i] + delta_e[i])  # type: ignore
        return out2

def crop_xy(
    x: _Array1d,
    y: _Array1d | _ArrayNd,
    bounds: tuple[int | float, int | float],
    mode: Literal["index", "value"] = "index",
):
    """
    Crop x and y data via bounds either by index of bounds or
    when they reach value in x.

    Arguments:
        x: x data (1d array)
        y: y data(1d/nd array)
        bounds: bounds to crop between (lower, upper)
        mode: whether the bounds specify indices or values in
          x to crop the data by.

    Returns:
        tuple (tuple): tuple containing:
            xcrop: Cropped x-data
            ycrop: Cropped y-data
    """

    if mode == "index":
        lower = int(bounds[0])
        upper = int(bounds[-1])
    else:
        upper = int(np.abs(x - bounds[-1]).argmin())
        lower = int(np.abs(x - bounds[0]).argmin())
    if x.ndim == 1:
        xcrop = x[lower:upper]
    else:
        xcrop = x[:, lower:upper]
    if y.ndim == 1:
        ycrop = y[lower:upper]
    else:
        ycrop = y[:, lower:upper]
    return xcrop, ycrop

# fitting

def calc_overlap_score(
    target,
    reference
) -> float:
    """
    Get the fractional similarity between two 1D arrays.

    Arguments:
        arr: Target array.
        reference: Reference array.

    Returns:
        score: Overlap of two arrays as a fraction of`target`.

    """
    overlap = np.intersect1d(target, reference)
    score = len(overlap) / len(target)
    return score

def check_energy_overlap(
    data,
    components,
    tol: float = 0.3,
):
    """
    Filter a set of data and components to find a common energy range.
    Data that has less than 30% (default) similarity with the data's energy range will
    be removed. <br/>
    If the experimental data spans the reference data it is kept in the set.

    Arguments:
        data: Experimental data.
        components: List of reference datasets.
        tol (Optional): Tolerance for removing components. Higher = lower tolerance.
    Returns:
        tuple: tuple containing:
            data: Same data from arguments.
            components_out: list of filtered components.
    """
    if isinstance(data, tuple):
        x = data[0]
    else:
        x = data.energy
    espace_data = np.linspace(x[0], x[-1], 10)

    if components is not None:
        flagged_components = []
        for i in range(len(components)):
            tmp = components[i]
            if isinstance(tmp, tuple):
                x = tmp[0]
            else:
                x = tmp.energy
            espace = np.linspace(x[0], x[-1], 10)
            score = calc_overlap_score(espace_data, espace)
            if score < tol:
                if espace[0] < espace_data[0] and espace[-1] > espace_data[-1]:
                    continue
                else:
                    flagged_components.append(i)
        components_out = [
            components[i] for i in range(len(components)) if i not in flagged_components
        ]
    else:
        components_out = None

    return data, components_out


def get_energy_ranges(
    data,
    components,
) -> tuple[float, float]:
    """
    Get highest and lowest starting/ending energies for data and \
    list of components.

    Arguments:
        data: Optional experimental (spectrum or energy or x,y values).
        components: Reference data (list of spectrum or energy or x,y values).

    Returns:
        tuple: tuple containing:
            Emin: Largest starting energy across all scans.
            Emax: Lowest ending energy across all scans.

    """
    min_e, max_e = [], []
    if data is not None:
        if isinstance(data, np.ndarray):
            min_e.append(data[0])
            max_e.append(data[-1])
        elif isinstance(data, tuple):
            min_e.append(data[0][0])
            max_e.append(data[0][-1])
        else:
            min_e.append(data.energy[0])
            max_e.append(data.energy[-1])

    for c in components:
        if isinstance(c, np.ndarray):
            min_e.append(c[0])
            max_e.append(c[-1])
        elif isinstance(c, tuple):
            min_e.append(c[0][0])
            max_e.append(c[0][-1])
        else:
            min_e.append(c.energy[0])
            max_e.append(c.energy[-1])

    return np.max(min_e), np.min(max_e)


def crop_fit_data(
    data,
    components,
    bounds: tuple[float, float],
):
    """
    Crop data optional and fit components by given bounds in
    energy.

    Arguments:
        data (Optional): A spectrum or tuple of (x, y) data.
        components (Optional): A list of spectra or tuples of (x, y) data.
        bounds: Tuple of bounds (in x) to crop data by.

    Returns:
        tuple (tuple): tuple containing:
            data_out: None if no data or cropped data as dict of x and y data.
            comps_out: None if no components or cropped components as list of dicts
              of x and y data.
            target_length: Minimum length across the data and components.
    """
    npoints = []
    if data is not None:
        data_out = {}
        if isinstance(data, tuple):
            x = data[0]
            y = data[-1]
        else:
            x = data.energy
            y = data.mu
        xout, yout = crop_xy(x, y, bounds, mode="value")
        data_out = {"x": xout, "y": yout}
        npoints.append(len(xout))
    else:
        data_out = None

    if components is not None:
        comps_out = []
        for c in components:
            if isinstance(c, tuple):
                x = c[0]
                y = c[-1]
            else:
                x = c.energy
                y = c.mu
            xout, yout = crop_xy(x, y, bounds, mode="value")
            comps_out.append({"x": xout, "y": yout})
            npoints.append(len(xout))
    else:
        comps_out = None

    target_length = int(np.min(npoints))
    return data_out, comps_out, target_length


def interpolate_fit_data(
    data,
    components,
):
    """
    For optional data to fit and list of components perform the following filtering
    steps:<br/>
    &nbsp;(1) Filter components to remove ones which don't span the same energy as
      the experimental data. <br/>
    &nbsp;(2) Crop *data* and *components* to be in the smallest common energy range
      (so no data is interpolated onto a larger range that it spans). <br/>
    &nbsp;(3) Interpolate *data* and *components* to have an equal number of points
      equal to the lowest resolution spectrum.

    Arguments:
        data (Optional): Data to fit to as XasMeasurement or (x, y) tuple.
        components: List of components as XasMeasurement or (x, y) tuple.

    Returns:
        tuple (tuple): tuple containing:
            dtmp: None (if no data) or dict of filtered x,y fit data.
            ctmp: List of dicts of filtered x, y component data.
    """
    if isinstance(data, tuple):
        Ebounds = get_energy_ranges(data[0], components)  # noqa: N806
    else:
        Ebounds = get_energy_ranges(data, components)  # noqa: N806

    dtmp, ctmp, tl = crop_fit_data(data, components, Ebounds)

    for i in range(len(ctmp)):
        y, x = interpolate_with_bounds(
            x=ctmp[i]["x"], y=ctmp[i]["y"], npoints=tl, bounds=Ebounds
        )
        ctmp[i]["x"] = x
        ctmp[i]["y"] = y
    if data is not None:
        y, x = interpolate_with_bounds(
            x=dtmp["x"], y=dtmp["y"], npoints=tl, bounds=Ebounds
        )
        dtmp["x"] = x
        dtmp["y"] = y

    return dtmp, ctmp


# outliers:

def detect_outlier_scans(y:np.ndarray, scaling:float=3)\
    ->tuple:
    """
    Routine previously from b18 repetitions (autoprocessing) for
    identifying if a scan in a series of repetition scans is an outlier.

    Arguments:
        y (np.ndarray): Stacked absorption data.
        scaling (float, optional): Tolerance factor for outlier scans (larger = higher\
              tolerance).

    Returns:
        tuple (tuple): tuple containing:
            med_ssq (np.ndarray): ssq.
            out_pos (np.ndarray | None): Scan numbers for outliers\
                (`None` if no outliers found).
            mad (float): MAD.
    """
    out_pos = None
    y_n = (y.T - y.mean(axis=1)) / y.std(axis=1).T
    y_med = np.median(y_n, axis=0)

    fit_data = np.ones([4, y_med.shape[0]])
    fit_data[0, :] = y_med
    fit_data[2, :] = np.arange(y_med.shape[0])
    fit_data[3, :] = np.arange(y_med.shape[0]) ** 2

    fitted = lstsq(fit_data.T, y_n.T)[0]
    med_baseline = fit_data.T @ fitted
    med_diff = y_n - med_baseline.T

    med_ssq = (med_diff**2).sum(axis=1)
    mad = np.median(np.abs(med_ssq - np.median(med_ssq)))
    vals = np.abs(med_ssq - np.mean(med_ssq)) - mad

    test = vals > mad * scaling
    if np.any(test):
        out_pos = np.nonzero(test)[0]

    return vals, out_pos, mad

def remove_outlier_scans(ydata, out_pos)->tuple[np.ndarray,np.ndarray]:
    keep = np.array([i for i in range(ydata.shape[0]) if i not in out_pos])
    outscans = ydata[out_pos,:]
    corrected = ydata[keep,:]
    return corrected, outscans