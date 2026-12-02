import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import numpy as np
from typing import Literal

class LineCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None):
        fig = Figure()
        self.parent = parent
        self.ax = fig.add_subplot()
        super().__init__(fig)

    def clear_plot(self):
        self.ax.clear()

    def plot_single_data(self, x:np.ndarray|list[np.ndarray], 
                y:np.ndarray|list[np.ndarray],
                xy_mode:Literal["single", "stack", "multi"]):
        
        self.clear_plot()
        if xy_mode == "single":
            self.ax.plot(x, y)
        if xy_mode == "multi":
            [self.ax.plot(x[i], y[i]) for i in range(len(x))]
        if xy_mode == "stack":
            x = x.ravel()
            self.ax.plot(x, y.T)

        self.draw_idle()

    def plot_data(self, x:np.ndarray|list[np.ndarray],
                        y:np.ndarray|list[np.ndarray]|list[list[np.ndarray]],
                        xy_mode:Literal["single", "stack", "multi"]|None=None,
                        labels = None):
        if labels is None:
            self.plot_single_data(x, y, xy_mode)
        else:
            self.plot_multi_data(x, y, labels)

    def plot_multi_data(self, x:np.ndarray|list[np.ndarray], 
                        y:list[np.ndarray]|list[list[np.ndarray]], 
                        labels:list[str]):
        self.clear_plot()

        if isinstance(x, np.ndarray):
            x = x.ravel()
            for i in range(len(y)):
                if isinstance(y[i], np.ndarray) and y[i].ndim > 1:
                        self.ax.plot(x, y[i].T, label=labels[i])
                else:
                    self.ax.plot(x, y[i], label=labels[i])
        else:
            for i in range(len(x)):
                if isinstance(y, np.ndarray) and y.ndim > 1:
                    self.ax.plot(x[i], y[i].T, label=labels[i])
                else:
                    self.ax.plot(x[i], y[i], label=labels[i])

        self.ax.legend()
        self.draw_idle()