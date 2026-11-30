import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import numpy as np
from matplotlib.widgets import RectangleSelector
from typing import Callable
from matplotlib.backend_bases import MouseEvent
from typing import Any, Literal

class RoiCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None,
                 on_roi_change:Callable[[MouseEvent, MouseEvent],Any]=None):
        fig = Figure()
        self.parent = parent
        self.ax = fig.add_subplot()

        super().__init__(fig)

        self.x = None
        self.y = None
        self._colorbar = None

        self.roi_select = RectangleSelector(ax=self.ax, 
            onselect=on_roi_change, useblit=True, 
            minspanx=1, minspany=0.5, spancoords="data",
            interactive=True, props={"edgecolor": "red",
            "alpha":0.2, "fill":True})
        

    def clear_plot(self):
        if self._colorbar is not None:
            self._colorbar.remove()
            self._colorbar = None
        
        self.ax.clear()
        
    def plot_data(self, x:np.ndarray|list[np.ndarray],
                  y:np.ndarray|list[np.ndarray],
                 xy_mode:Literal["single", "stack", "multi", "multi-stack"],
                 labels=None):
        
        self.x = x
        self.y = y

        self.clear_plot()

        if xy_mode == "stack":
            img = self.ax.imshow(self.y, aspect="auto",
                        interpolation=None, origin="upper",
                        extent=[0, len(x), 0, y.shape[0]-1],
                        vmin =self.y.min(), vmax=self.y.max(),
                        norm=None)
            xticks = np.linspace(0, len(x), 5)

            if self.y.shape[0] < 20:
                yticks = np.arange(0, self.y.shape[0]-1, 1)
                yticklabels = np.arange(1, self.y.shape[0], 1)
            else:
                yticks = np.linspace(0, self.y.shape[0]-1, 20)
                yticklabels = np.linspace(1, self.y.shape[0], 20, dtype=int)
  
            xlabels = [round(xi, 2) for xi in np.linspace(x[0], x[-1], 5)]

        if xy_mode == "multi":
            
            xmax = np.nanmax([len(x) for x in self.x])

            img = self.ax.imshow(self.y, vmin=np.min(self.y),
                            vmax=np.max(self.y), aspect="auto",
                            interpolation=None, origin="upper",
                            extent=[0, xmax, 0, len(x)])

            xticks = np.linspace(0, xmax, 5)
            emin = np.nanmin([x[0] for x in self.x])
            emax = np.nanmax([x[-1] for x in self.x])
            xlabels = [round(x, 2) for x in np.linspace(emin, emax, 5)]

            if len(x) < 20:
                yticks = np.arange(0, len(x), 1)
                yticklabels = np.arange(1, len(x)+1, 1)
            else:
                yticks = np.linspace(0, len(x), 20)
                yticklabels = np.linspace(1, len(x)+1, 20, dtype=int)

        if xy_mode == "multi-stack":
            self.ax.clear(); self.draw_idle()
            return

        self._colorbar = self.ax.figure.colorbar(img, ax=self.ax)
    
        self.ax.set(xticks=xticks, xticklabels=xlabels, yticks=yticks, yticklabels=yticklabels)

        self.ax.set_ylabel("index")

        self.draw_idle()