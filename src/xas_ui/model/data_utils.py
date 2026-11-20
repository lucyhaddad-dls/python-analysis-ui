import numpy as np
from typing import Literal, Any
from xas_toolbox.io import XasMeasurement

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