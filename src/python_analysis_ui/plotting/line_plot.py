import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import numpy as np
from python_analysis_ui.utils.data import get_xy_mode

class LineCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None):
        fig = Figure()
        self.parent = parent
        self.ax = fig.add_subplot()
        super().__init__(fig)

        self._xlabel = "energy"
        self._ylabel = "$\mu$"

    def clear_plot(self):
        self.ax.clear()

    def plot_data(self, x:np.ndarray|list[np.ndarray], 
                y:np.ndarray|list[np.ndarray],
                xlabel:str="energy", ylabel:str="$\mu$",):
        self.clear_plot()

        self._xlabel = xlabel
        self._ylabel = ylabel
        mode = get_xy_mode(x, y)
        if mode == "single":
            self.ax.plot(x, y)
        if mode == "multi":
            [self.ax.plot(x[i], y[i]) for i in range(len(x))]
        if mode == "stack":
            self.ax.plot(x, y.T)

        self.ax.set_xlabel(self._xlabel)
        self.ax.set_ylabel(self._ylabel)

        self.draw_idle()

from PySide6.QtWidgets import (QHBoxLayout, QWidget, QVBoxLayout, QComboBox,
                               )
from python_analysis_ui.utils.data import DataHolder

class Plot1dWidget(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.data_holder = data_holder
        self._xlabel:str = "energy"
        self._ylabel:str = "mu"

        layout = QVBoxLayout()
        self.setLayout(layout)

        self.plot = LineCanvas(self)
        layout.addWidget(self.plot)

    def update_xy_data(self):
        if not hasattr(self.data_holder, "data"):
            self.plot.clear_plot()
            return
        y = getattr(self.data_holder.data, self._ylabel)
        x = getattr(self.data_holder.data, self._xlabel)
        self.plot.plot_data(x, y, self._xlabel, self._ylabel)