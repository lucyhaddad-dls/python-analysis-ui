import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import numpy as np
from python_analysis_ui.utils.data import get_xy_mode


class LineCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None):
        fig = Figure()

        self.ax = fig.add_subplot()
        super().__init__(fig)

    def clear_plot(self):
        self.ax.clear()

    def plot_data(self, x:np.ndarray|list[np.ndarray], 
                y:np.ndarray|list[np.ndarray],
                xlabel:str="energy", ylabel:str="$\mu$",):
        self.clear_plot()

        mode = get_xy_mode(x, y)
        if mode == "single":
            self.ax.plot(x, y)
        if mode == "multi":
            [self.ax.plot(x[i], y[i]) for i in range(len(x))]
        if mode == "stack":
            self.ax.plot(x, y.T)

        self.ax.set_xlabel(xlabel)
        self.ax.set_ylabel(ylabel)

        self.draw_idle()