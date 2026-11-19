import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import numpy as np
from python_analysis_ui.utils.data import get_xy_mode
from matplotlib.widgets import RectangleSelector
from typing import Callable

from matplotlib.backend_bases import MouseEvent
from typing import Any

class RoiCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None,
                 on_roi_change:Callable[[MouseEvent, MouseEvent],Any]=None):
        fig = Figure()
        self.parent = parent
        self.ax = fig.add_subplot()

        super().__init__(fig)

        self._colorbar = None
        self.mode = None
        self.x = None
        self.y = None

        # add a "add new region"/"save region" option?
        self.roi_select = RectangleSelector(ax=self.ax, 
            onselect=on_roi_change, useblit=True, 
            minspanx=1, minspany=1, spancoords="data",
            interactive=True, props={"edgecolor": "red",
            "alpha":0.2, "fill":True})

    def clear_plot(self):
        if self._colorbar is not None:
            self._colorbar.remove()
            self._colorbar = None
        
        self.ax.clear()
        
    def plot_data(self, x:np.ndarray|list[np.ndarray],
                  y:np.ndarray|list[np.ndarray],
                  xlabel:str="energy",
                  ylabel:str=None):

        mode = get_xy_mode(x, y)
        self.mode = mode
        self.x = x
        self.y = y

        self.clear_plot()

        if mode == "stack":
            xydata = np.vstack((np.arange(0, len(x), 1), y))
            img = self.ax.imshow(xydata, aspect="auto",
                        interpolation=None, origin="lower",
                        extent=[0, len(x), 0, y.shape[0]],
                        vmin =y.min(), vmax=y.max())
            
            xticks = np.linspace(0, len(x), 5)

            if y.shape[0] < 20:
                yticks = np.arange(0, y.shape[0]-1, 1)
                yticklabels = np.arange(1, y.shape[0], 1)
            else:
                yticks = np.linspace(0, y.shape[0]-1, 20)
                yticklabels = np.linspace(1, y.shape[0], 20, dtype=int)
            xlabels = [round(x, 2) for x in np.linspace(x[0], x[-1], 5)]

        if self.mode == "multi":
            
            xmax = np.nanmax([len(x) for x in x])
            xydata = np.vstack((np.arange(0, xmax, 1), y))

            img = self.ax.imshow(xydata, vmin=np.min(y),
                            vmax=np.max(y), aspect="auto",
                            interpolation=None, origin="lower",
                            extent=[0, xmax, 0, len(x)-1])
            xticks = np.linspace(0, xmax, 5)
            emin = np.nanmin([x[0] for x in x])
            emax = np.nanmax([x[-1] for x in x])
            xlabels = [round(x, 2) for x in np.linspace(emin, emax, 5)]

            if len(x) < 20:
                yticks = np.arange(0, len(x)-1, 1)
                yticklabels = np.arange(1, len(x), 1)
            else:
                yticks = np.linspace(0, len(x)-1, 20)
                yticklabels = np.linspace(1, len(x), 20, dtype=int)

        self._colorbar = self.ax.figure.colorbar(img, ax=self.ax)
    
        self.ax.set(xticks=xticks, xticklabels=xlabels, yticks=yticks, yticklabels=yticklabels)

        self.ax.set_ylabel("index")
        self.ax.set_xlabel(xlabel)

        self.draw_idle()

