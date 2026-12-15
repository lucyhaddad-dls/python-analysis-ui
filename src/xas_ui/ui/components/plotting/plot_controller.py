import numpy as np
from xas_ui.model.data_utils import get_xy_mode
from typing import Literal

class PlotController:
    def __init__(self, x:np.ndarray|list[np.ndarray|int|float],
                 y:np.ndarray|list[np.ndarray|int|float],
                 line_labels:list[str]|None=None,
                 xlabel:str|None=None, 
                 ylabel:str|None=None):
        
        self._use_legend:bool = False
        self._use_labels:bool = False
        self.x: np.ndarray|list[np.ndarray|int|float]
        self.y: np.ndarray|list[np.ndarray|int|float]
        self.xy_mode: Literal["single", "multi", "stack"]
        self.xlabel: str | None 
        self.ylabel: str | None
        self.line_labels: str| list[str] | None = None


        if isinstance(x, list):
            if not isinstance(x[0], np.ndarray): x = np.array(x, dtype=type(x[0]))
        if isinstance(y, list):
            if not isinstance(y[0], np.ndarray): y = np.array(y, dtype=type(y[0]))

        self.xy_mode = get_xy_mode(x, y)
        if self.xy_mode == "stack":
            x = x.ravel()
        self.x = x; self.y = y

        if line_labels is not None:
            self._use_legend = True

        self.xlabel = xlabel; self.ylabel = ylabel
        if self.xlabel is not None and self.ylabel is not None:
            self._use_labels = True

        # return an appropriate figure/set of figures.
        def plot_data(self):
            ...
            # line plot / image plot / both returned here.