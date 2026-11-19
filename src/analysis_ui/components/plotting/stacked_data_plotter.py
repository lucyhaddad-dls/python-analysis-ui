from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget)
import numpy as np
from analysis_ui.utils.data_model import get_xy_mode
from .line_plot import LineCanvas
from .roi_split_plot import RoiSplitPlot
from xas_toolbox.io import XasMeasurement

class StackedDataPlotter(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(self.stackview)

        plot_1d = LineCanvas(self)
        plot_nd = RoiSplitPlot(self)
        self.plots = [plot_1d, plot_nd]
        [self.stackview.addWidget(w) for w in self.plots]

    def plot_data(self, data:XasMeasurement, 
                  xlabel="energy", ylabel="mu"):

        xdata = data._get_value(xlabel)
        ydata = getattr(data, ylabel)
        mode = get_xy_mode(xdata, ydata)
        if mode == "single":
            self.stackview.setCurrentIndex(0)
        else:
            self.stackview.setCurrentIndex(1)
        current_plot = self.plots[self.stackview.currentIndex()]

        current_plot.plot_data(xdata, ydata, xlabel, ylabel)
