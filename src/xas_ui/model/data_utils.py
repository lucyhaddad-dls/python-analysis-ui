import numpy as np
from typing import Literal, Any
from xas_toolbox.io import XasMeasurement
from xas_toolbox.xas.alignment import align_stack
from xas_toolbox.xas.edges.find_e0 import compare_e0s, get_edge_symbol

def get_xy_mode(x:np.ndarray|list[np.ndarray]|None, y:np.ndarray|list[np.ndarray]|None)\
    ->Literal["single","multi","stack"]|None:
    if x is None or y is None:
        return None

    if isinstance(x, np.ndarray):
        if x.ndim > 1: mode = "multi"
        else:
            if isinstance(y, np.ndarray) and y.ndim > 1:
                mode = "stack"
            if isinstance(y, np.ndarray) and y.ndim == 1:
                mode = "single"
            if isinstance(y, list) and len(y) == len(x):
                y = np.array(y)
                mode = "single"
    else:
        if len(x) == 1:
            x = np.array(x)
            y = np.array(y)
            mode = "single"
        else:
            mode = "multi"

    return mode


def check_aq_mode(data:XasMeasurement)\
    ->list[Literal["transmission", "fluorescence", "reference"]]:

    available = []

    if data.transData.mutrans is not None:
        available.append("transmission")
    if data.fluorData.mufluor is not None:
        available.append("fluorescence")
    if data.refData.murefer is not None:
        available.append("reference")

    return available


def guess_edge_meta(x:np.ndarray, y:np.ndarray, symbol:str|None)-> tuple[str|list[str], str|list[str],bool]:
        mode = get_xy_mode(x, y)
        error = False

        if len(symbol) == 0 or symbol is None:
            out = get_edge_symbol(x, y)
            if mode == "single":
                symbols = out[0]
                edge = out[-1]
            else:
                symbols = list(set([o[0] for o in out]))
                edge = list(set(o[1] for o in out))
                if len(edge) == 1: edge = edge[0]
                if len(symbols) == 1:
                    symbols = symbols[0]
                else: error = True
        else:
            edge = get_edge_symbol(x, y, symbol)
            symbols = symbol

        if not isinstance(edge, str): error = True

        return edge, symbols, error

def get_e0_shifts(xdata, ydata, ref_symbol, xy_mode):
    if xy_mode != "multi":
        e0_pred, e0_calc = compare_e0s(xdata, ydata, ref_symbol)
    else:
        e0_pred, e0_calc = [], []
        for i in range(xdata.shape[0]):
            e0p, e0c = compare_e0s(xdata[i,:], ydata[i,:], ref_symbol)
            e0_pred.append(e0p); e0_calc.append(e0c)
    return e0_pred, e0_calc

def align_and_stack(data:XasMeasurement):
    """
    For data with many-dim x and y, interpolate and stack
    datasets so that the same energy axis can be used.
    """
    data = align_stack(data)

    data.auxData.energy = data.energy
    if data.mode == "fluorescence":
        data.fluorData.mufluor = data.mu
    if data.mode == "transmission":
        data.transData.mutrans = data.mu

    return data

def get_exp_properties(dataset:XasMeasurement)->dict[str, list[str]]:
    """
    Get data on arrays present in an XasMeasurement object.
    """
    props = {}

    dsets = [dataset.fluorData, dataset.transData, dataset.auxData]
    propkeys = ["fluorescence", "transmission", "auxilliary", "reference"]

    for dset, key in list(zip(dsets, propkeys)):
        props[key] = []
        for k in dset.__dict__.keys():
            if k == "_get_value": continue
            if k == "energy": continue
            k = str(k.split("_")[1:][0])

            if propkeys == dataset.mode:
                if "mu" in k: continue
            try:
                val = getattr(dset, k)
            except:
                continue
            if val is not None:
                if isinstance(val, np.ndarray):
                    props[key].append(k)
            else:
                continue

    props["main"] = ["mu", "energy"]

    return props

def value_from_prop(data:XasMeasurement, 
                    dset:Literal["main", "fluorescence", "transmission", 
                    "reference", "auxilliary"],
                    val:str):
    if dset == "main":
        return getattr(data, val)

    if dset == "fluorescence":
        return getattr(data.fluorData, val)
    if dset == "auxilliary":
        return getattr(data.auxData, val)
    if dset == "transmission":
        return getattr(data.transData, val)
    if dset == "reference":
        return getattr(data.refData, val)
