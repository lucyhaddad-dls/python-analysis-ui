import numpy as np
from typing import Literal, Any
from xas_toolbox.io import XasMeasurement
from xas_toolbox.xas.alignment import align_stack
from xas_toolbox.xas.edges.find_e0 import compare_e0s, get_edge_symbol

def get_xy_mode(x:np.ndarray|list[np.ndarray]|None, 
                y:np.ndarray|list[np.ndarray]|None)\
    ->Literal["single","multi","stack"]|None:

    if x is None or y is None:
        return None

    if isinstance(x, np.ndarray):
   
        if x.ndim > 1:
            if x.shape[0] > 1:
                return "multi"
            else: x = x.ravel()
        if isinstance(y, np.ndarray):
            if y.ndim > 1:
                if y.shape[0] > 1: return "stack"
                else: y = y.ravel(); return "single"
    
            if y.ndim == 1: return "single"
        else:
            if len(x) == len(y):
                y = np.array(y)
                return "single"
    else:
        if len(x) == 1:
            x = np.array(x)
            y = np.array(y)
            return "single"
        else: return "multi"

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

            if key == dataset.mode:
                if "mu" in k:
                    continue
            if key == "auxilliary":
                if k == "energy":
                    continue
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

