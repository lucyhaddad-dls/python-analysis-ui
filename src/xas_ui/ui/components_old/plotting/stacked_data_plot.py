
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget)

from .line_plot import LineCanvas
from .roi_widget import RoiWidget
from xas_ui.model.data_model import XYData, get_xy_mode

class StackedDataPlot(QWidget):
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

    def clear_plot(self):
        self.plots[0].clear_plot()
        self.plots[1].clear_plot()

    def plot_data(self, xdata, ydata, xy_mode):
        if xy_mode == "single":
            self.stackview.setCurrentIndex(0)
        else:
            self.stackview.setCurrentIndex(1)
        current_plot = self.plots[self.stackview.currentIndex()]

        current_plot.plot_data(xdata, ydata, xy_mode)

    def plot_raw_data(self, data:XYData):
        xymode = get_xy_mode(data.xdata, data.ydata)
        self.plot_data(data.xdata, data.ydata, xymode)