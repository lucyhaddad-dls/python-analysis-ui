# stackview widget for viewing 1d versus nd data.

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget)
import numpy as np
from python_analysis_ui.utils.data import DataHolder, get_xy_mode
from .line_plot import Plot1dWidget, LineCanvas
from .roi_plot import RoiPlot, RoiWidget
from ..empty_widget import EmptyWidget

class DataPlotter(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        self._xlabel = "energy"
        self._ylabel = "mu"

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(self.stackview)

        plot_1d = LineCanvas(self)
        plot_nd = RoiWidget(self)
        self.plots = [plot_1d, plot_nd]
        [self.stackview.addWidget(w) for w in self.plots]

    def plot_data(self, xdata, ydata, xlabel=None, ylabel=None):
        mode = get_xy_mode(xdata, ydata)
        if mode == "single":
            self.stackview.setCurrentIndex(0)
        else:
            self.stackview.setCurrentIndex(1)
        current_plot = self.plots[self.stackview.currentIndex()]

        current_plot.plot_data(xdata, ydata, self._xlabel, self._ylabel)




class DataPlot(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.parent = parent
        self.data_holder = data_holder

        self._xlabel:str = "energy"
        self._ylabel:str = "mu"

        self.stackview = QStackedWidget(self)

        layout = QVBoxLayout()
        layout.addWidget(self.stackview)
        self.setLayout(layout)

        plot_1d = Plot1dWidget(self.data_holder, self)
        plot_nd = RoiPlot(self.data_holder, self)
        self.plots = [plot_1d, plot_nd]
        [self.stackview.addWidget(w) for w in self.plots]
    
    def update_view(self):
        x = getattr(self.data_holder.data, self._xlabel)
        y = getattr(self.data_holder.data, self._ylabel)
        mode = get_xy_mode(x, y)
        if mode == "single":
            self.stackview.setCurrentIndex(0)
            self.plots[0].update_xy_data()
        else:
            self.stackview.setCurrentIndex(1)
            self.plots[1].update_xy_data()