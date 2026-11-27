
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget)

from .line_canvas import LineCanvas
from .roi_widget import RoiWidget
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.model.model import ExpData, ProcData
from typing import Literal
from functools import partial

class StackedDataPlot(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        self._xlabel = "energy"
        self._ylabel = "mu"

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(self.stackview)
        self.x_combo = QComboBox()
        self.y_combo = QComboBox()
        self.x_combo.currentIndexChanged.connect(partial(self.on_combo_change, "x", self._xlabel))
        self.y_combo.currentIndexChanged.connect(partial(self.on_combo_change, "y", self._ylabel))
        combo_layout = QHBoxLayout()
        [combo_layout.addWidget(w) for w in [self.x_combo, self.y_combo]]
        plot_1d = LineCanvas(self)
        plot_nd = RoiWidget(self)
        self.plots = [plot_1d, plot_nd]

        [self.stackview.addWidget(w) for w in self.plots]
        layout.addLayout(combo_layout)

    def plot_data(self, xdata, ydata, xy_mode):
        if xy_mode == "single":
            self.stackview.setCurrentIndex(0)
        else:
            self.stackview.setCurrentIndex(1)
        current_plot = self.plots[self.stackview.currentIndex()]
        
        current_plot.plot_data(xdata, ydata, xy_mode)

    def plot_raw_data(self, data:ExpData|ProcData):
        self.get_legend_data(data)
        xymode = get_xy_mode(data.xdata, data.ydata)
        self.plot_data(data.xdata, data.ydata, xymode)

    def get_legend_data(self, data:ExpData|ProcData):
        self.x_combo.clear()
        self.y_combo.clear()

        xy_labels = data.get_xy_options()
        self.x_combo.addItems(xy_labels)
        self.y_combo.addItems(xy_labels)
        self._ylabel = data.ylabel
        self._xlabel = data.xlabel
        self.x_combo.setCurrentText(data.xlabel)
        self.y_combo.setCurrentText(data.ylabel)


    def on_combo_change(self, axis:Literal["x", "y"],
                        default:str, val):
    
        if axis == "x":
            if self.x_combo.currentText() == "": return
            if self.x_combo.currentText() is None: return
            if self.x_combo.currentText() == default: return
            value = self.x_combo.currentText()
        if axis == "y":
            if self.y_combo.currentText() == "": return
            if self.y_combo.currentText() is None: return
            if self.y_combo.currentText == default: return
            value = self.y_combo.currentText()
     
        print(f"change in {axis} to {value}")


