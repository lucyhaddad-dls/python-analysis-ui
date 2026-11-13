"""
list of WIP routines in different branches of the toolbox.
"""

"""
Data processing required to be ran fitting is done.
"""

import numpy as np
from xas_toolbox.utils.maths.interpolate import interpolate_with_bounds
from xas_toolbox.utils.maths.interpolate import interpolate_data
from xas_toolbox.xas.edges import calc_e0
from xraydb import guess_edge
from xas_toolbox.utils.xray import _edges
from xraylib import EdgeEnergy, SymbolToAtomicNumber
from xas_toolbox.io import XasMeasurement
import logging


logger = logging.getLogger(__name__)

# edge meta guesses:

def get_edge_symbol(x:np.ndarray, y:np.ndarray, symbol:str=None)-> str|list[str]:
    if symbol is not None:
        out = edge_from_symbol_wrapper(x, y, symbol)
    else:
        if x.ndim == 1:
            e0, idx, no = calc_e0(x, y)
            if isinstance(e0, list):
                out = guess_edge(e0[0])
            else: out = guess_edge(e0)
        else:
            out = []
            for i in range(x.shape[0]):
                e0, idx, no = calc_e0(x[i,:], y[i,:])
                if isinstance(e0, list):
                    out.append(guess_edge(e0[0]))
                else:
                    out.append(guess_edge(e0))
    return out
        
def edge_from_symbol(x: np.ndarray, y: np.ndarray, symbol: str) -> str:
    """
    Get absorption edge label for a sample with unkown edge but
    known absorbing atom.

    Args:
        x (np.ndarray): (1d) Array of energy values.
        y (np.ndarray): (1d) Array of absorption values.
        symbol (str): Absorbing atom label.

    Returns:
        edge (str): Absorption edge label.
    """
    Z = SymbolToAtomicNumber(symbol)  # noqa: N806
    e0, ec, eno = calc_e0(x, y)
    e0s = np.array([EdgeEnergy(Z, i) for i in range(len(_edges[:5]))])
    diffs = np.abs(e0s - e0[0])
    edge = _edges[np.where(diffs == diffs.min())[0][0]]
    return edge

def edge_from_symbol_wrapper(x:np.ndarray, y:np.ndarray, symbol:str)->str|list[str]:
    if x.ndim > 1:
        for i in range(x.shape[0]):
            edge = edge_from_symbol(x[i,:], y[i,:], symbol=symbol)
    else:
        edge = edge_from_symbol(x, y, symbol)
        edge = list(set(edge))
        if len(edge) == 1:
            edge = edge[0]
    return edge

def compare_e0s(x: np.ndarray, y: np.ndarray, symbol: str | None = None, edge: str | None = None):
    """
    Get a tabulated e0 value from either sample metadata for absorbing atom + edge
    or guess these values.

    Arguments:
        x (np.ndarray): (1d) Array of energy values.
        y (np.ndarray): (1d) Array of absorption values.
        symbol (str | None, Optional): Absorbing atom (set to `None` if not known).
        edge (str | None, Optional): Absorbing edge (set to `None` if not known).

    Returns:
        tuple (tuple): Tuple containing:
            e0_pred (float): Tabulated e0 from given/prediced `symbol` and `edge`.
            e0_calc (float): Calcuated e0 from `x` and `y`.
    """
    e0_calc, idx, no = calc_e0(x, y)
    e0_calc = e0_calc[0]
    if edge is None:
        symbol, edge = guess_edge(e0_calc)
    else:
        edge = edge_from_symbol_wrapper(x, y, symbol)

    e0_pred = EdgeEnergy(SymbolToAtomicNumber(symbol), _edges.index(edge.upper()))*1e3
    if e0_calc is not None:
        return e0_pred, e0_calc
    else:
        raise ValueError("Not able to find e0 for dataset.")    

# alighment (old)
def shift_to_iref(energy:np.ndarray, del_e:float|np.ndarray)->np.ndarray:
    """
    Shift energy array by vector given from *get_iref_shift()*.
    """
    en_out = np.empty_like(energy)
    if len(energy.shape) != 1:
        for m in range(energy.shape[0]):
            en_out[m,:] = energy[m,:] + del_e[m]
    else:
        en_out = energy + del_e
    return en_out

      

# cropping

def crop_xy(
    x,
    y,
    bounds,
    mode="index",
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

    xcrop = x[lower:upper]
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


# (old) align

def get_target_energy(x: np.ndarray) -> np.ndarray:
    """
    Given nscans * npoints energy axis, find min, max and npoints
    for each scan. <b>This is meant for use with scans that are
    close in energy-range but just have some small differences.</b>

    Args:
        x (np.ndarray): nd array of energy values for a series of scans.

    Returns:
        x_t (np.ndarray): 1d array of energy spanning min. range shared by all `x` and with
                          energy resolution matching lowest value in the set `x`.
    """  # noqa: E501
    startvals = np.nanmin(x, axis=1)
    endvals = np.nanmax(x, axis=1)
    e_start = np.max(startvals)
    e_stop = np.min(endvals)

    if e_stop <= e_start:
        raise ValueError("Scans too dissimilar to correct energy axis.")

    Edensity = 0  # noqa: N806
    for i in range(x.shape[0]):
        masked = np.ma.masked_invalid(x[i, :]).compressed()

        density = (masked[-1] - masked[0]) / len(masked)
        if density >= Edensity:
            Edensity = density  # noqa: N806

    npts = int((e_stop - e_start) / Edensity)
    x_t = np.linspace(e_start, e_stop, npts)

    return x_t


def interp_stack(
    xval: np.ndarray, yval: np.ndarray | None, x_t: np.ndarray
) -> np.ndarray | None:
    """
    Interpolate a stack of x and y data onto target axis (assumes that
    fill value for differently sized elements of x and y is `NaN`).

    Arguments:
        xval (np.ndarray): (nd) Array of x (energy) values.
        yval (np.ndarray): (nd) Array of y (absorption) values.
        x_t (np.ndarray): 1d x-array to interpolate the data onto.

    Returns:
        y_out (np.ndarray|None): The interpolated y data.
    """
    if yval is None:
        return

    y_out = np.empty((yval.shape[0], len(x_t)))

    for i in range(yval.shape[0]):
        xtmp = np.ma.masked_invalid(xval[i, :]).compressed()
        ytmp = np.ma.masked_invalid(yval[i, :]).compressed()
        interp_tmp = interpolate_data(xtmp, ytmp, x_t)
        y_out[i, :] = interp_tmp
    return y_out


def align_stack(scan: XasMeasurement) -> XasMeasurement:
    """
    Find common energy axis for stacked data and interpolate `mu`
    such that new datapoints are not introduced into the data.

    Arguments:
        scan (XasMeasurement): Stacked scan object.

    Returns:
        scan_out (XasMeasurement): Copy of input scan with properties `energy`
                                    and `mu` having the stack routine applied to
                                    them (all other properties/attrs will remain the
                                    same).

    Note/Example:
        If wanting to apply this routine on a different dataset within an `XasMeasurement`:
        ```
        stack = read_data(paths)
        stack = align_stack(stack)
        # e.g. align transmission data for fluorescence data:
        mutrans = stack.transData.mutrans
        #this works because original energy is kept the same:
        mutrans_interp = interp_stack(data.auxData.energy, mutrans, data.energy)
        # replace the old value with the new one:
        stack.transData.mutrans = mutrans_interp
        ```
    """  # noqa: E501
    if scan.energy.ndim == 1:
        logger.warning("Single energy axis cannot be stacked")
        return scan
    energy_out = get_target_energy(scan.energy)
    mu_out = interp_stack(scan.energy, scan.mu, energy_out)
    scan_out = XasMeasurement(get_value=scan._get_value)  # noqa: SLF001
    scan_out.energy = energy_out
    scan_out.mu = mu_out
    return scan_out
