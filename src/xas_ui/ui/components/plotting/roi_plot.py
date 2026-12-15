import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from .plot_controller import PlotController
from matplotlib.widgets import RectangleSelector
from typing import Callable
from matplotlib.backend_bases import MouseEvent
from typing import Any
import numpy as np

class RoiPlot(FigureCanvasQTAgg):
    def __init__(self,
                 on_region_change:Callable[[MouseEvent, MouseEvent], Any],
                 parent=None):
        fig = Figure()
        self.parent = parent
        self.ax = fig.add_subplot()
        super().__init__(fig)

        self.data: None | PlotController = None
        self._colorbar = None

        self.roi_select = RectangleSelector(ax=self.ax, 
                onselect=on_region_change, useblit=True, 
                minspanx=1, minspany=0.5, spancoords="data",
                interactive=True, props={"edgecolor": "red",
                "alpha":0.2, "fill":True})
        
    def clear_plot(self):
        if self._colorbar is not None:
            self._colorbar.remove()
            self._colorbar = None
        self.ax.clear()

    def plot_data(self, data:PlotController,):
        self.clear_plot()

        self.data = data
        if data.xy_mode == "stack":
            self.plot_stacked_data(data)
        if data.xy_mode == "multi":
            self.plot_multi_data(data)
        if data.xy_mode == "single":
            self.clear_plot()
            
    def plot_stacked_data(self, data:PlotController):
        img = self.ax.imshow(data.y, aspect="auto",
                                interpolation=None, origin="upper",
                                extent=[0, len(data.x), 0, data.y.shape[0]-1],
                                norm=None)
        xticks = np.linspace(0, len(data.x), 5)

        if data.y.shape[0] <= 20:
            yticks = np.arange(0, data.y.shape[0]-1, 1)
            yticklabels = np.arange(1, data.y.shape[0], 1)
        else: # replace this with some kind of scaling relation.
            yticks = np.linspace(0, data.y.shape[0]-1, 20)
            yticklabels = np.linspace(1, data.y.shape[0], 20, dtype=int)

        xlabels = [np.round(xi, 2) for xi in np.linspace(data.x[0], data.x[-1], 5)]
        self._colorbar = self.ax.figure.colorbar(img, ax=self.ax)
        self.ax.set(xticks=xticks, xticklabels=xlabels, yticks=yticks, yticklabels=yticklabels)
        self.ax.set_ylabel("index")

        if data._use_labels is True:
            self.ax.set_xlabel(data.xlabel)

        self.draw_idle()

    def plot_multi_data(self, data:PlotController):
        xmax = np.nanmax([len(x) for x in data.x])
        img = self.ax.imshow(data.y, vmin=np.min(data.y), vmax=np.max(data.y),
                             aspect="auto", interpolation=None, origin="upper",
                             extent=[0, xmax, 0, len(data.x)])
        
        xticks = np.linspace(0, xmax, 5)
        emin = np.nanmin([x[0] for x in data.x])
        emax = np.nanmax([x[-1] for x in data.x])
        xlabels = [round(x, 2) for x in np.linspace(emin, emax, 5)]
        if len(data.x) <= 20:
            yticks = np.arange(0, len(data.x), 1)
            yticklabels = np.arange(1, len(data.x)+1, 1)
        else:
            yticks = np.linspace(0, len(data.x), 20)
            yticklabels = np.linspace(1, len(data.x)+1, 20, dtype=int)

        self._colorbar = self.ax.figure.colorbar(img, ax=self.ax)
        self.ax.set(xticks=xticks, xticklabels=xlabels, yticks=yticks, yticklabels=yticklabels)
        self.ax.set_ylabel("index")

        if data._use_labels is True:
            self.ax.set_xlabel(data.xlabel)

        self.draw_idle()