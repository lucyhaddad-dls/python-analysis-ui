
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget)

from .line_canvas import LineCanvas
from .roi_widget import RoiWidget
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.model.model import ExpData, ProcData
from typing import Literal
from functools import partial
from .xy_combo import PlotCombos
import numpy as np

class StackedDataPlot(QWidget):
    def __init__(self, combo:bool=True,
                 parent=None):
        super().__init__()
        self.parent = parent
        self._combo = combo

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)
        plot_1d = LineCanvas(self)
        plot_nd = RoiWidget(self)
        self.plots:list[LineCanvas, RoiWidget] = [plot_1d, plot_nd]
        layout.addWidget(self.stackview)

        [self.stackview.addWidget(w) for w in self.plots]
        if self._combo is True:
            self.combo = PlotCombos(self)
            layout.addWidget(self.combo)

    def set_data(self, data:ExpData|ProcData):
        self.plot_data(data.xdata, data.ydata)
        if self._combo is True:
            self.combo.set_data(data)
            self.combo.signals.result.connect(partial(self.on_combo_change, data))
        
    def plot_data(self,
                  xdata:np.ndarray|list, 
                  ydata:np.ndarray|list,
                  multiple:bool=False,
                 labels:list[str]=None):
        
        xy_mode = get_xy_mode(xdata, ydata)

        if xy_mode == "single":
            self.stackview.setCurrentIndex(0)
            self.combo.y_combo.mode = "default"
        else:
            self.stackview.setCurrentIndex(1)
            self.combo.y_combo.mode = "radio"

        current_plot = self.plots[self.stackview.currentIndex()]
        if multiple is False:
            current_plot.plot_data(xdata, ydata, xy_mode)
        else:
            current_plot.plot_data(xdata, ydata, xy_mode, labels=labels)


    def on_combo_change(self, data:ExpData|ProcData,
                        xylabels):
        xlabels = xylabels["xlabels"]
        ylabels = xylabels["ylabels"]
        if len(ylabels) == 0 or len(xlabels) == 0:
            current_plot = self.plots[self.stackview.currentIndex()]
            current_plot.clear_plot()
            return

        xdata = data.value_from_prop(xlabels[0][0], xlabels[0][1])
        ydata = []
        for i in range(len(ylabels)):
            ydata.append(data.value_from_prop(ylabels[i][0], 
                                              ylabels[i][1]))
        
        if len(ylabels) > 1:
            self.plot_data(xdata=xdata, ydata=ydata,
                        multiple=True,
                       labels=[yl[1] for yl in ylabels])
        else:
            self.plot_data(xdata=xdata, ydata=ydata[0])