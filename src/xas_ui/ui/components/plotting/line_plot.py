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

    def plot_data(self, x:np.ndarray|list[np.ndarray], 
                y:np.ndarray|list[np.ndarray],
                xy_mode:Literal["single", "stack", "multi"]):
        
        self.clear_plot()
        if xy_mode == "single":
            self.ax.plot(x, y)
        if xy_mode == "multi":
            [self.ax.plot(x[i], y[i]) for i in range(len(x))]
        if xy_mode == "stack":
            self.ax.plot(x, y.T)

        self.draw_idle()

