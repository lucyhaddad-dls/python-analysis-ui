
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
    def __init__(self, combo:bool=True, parent=None):
        super().__init__()
        self.parent = parent
        self._combo = combo

        self._xlabel = "energy"
        self._ylabel = "mu"

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(self.stackview)

        plot_1d = LineCanvas(self)
        plot_nd = RoiWidget(self)
        self.plots = [plot_1d, plot_nd]

        [self.stackview.addWidget(w) for w in self.plots]
        if self._combo is True:
            self.combo = PlotCombos(self)
            layout.addWidget(self.combo)

    def plot_data(self, xdata, ydata, xy_mode, labels=None):
        if xy_mode == "single":
            self.stackview.setCurrentIndex(0)
        else:
            self.stackview.setCurrentIndex(1)

        current_plot = self.plots[self.stackview.currentIndex()]
        
        current_plot.plot_data(xdata, ydata, xy_mode,
                               labels)

    def plot_raw_data(self, data:ExpData|ProcData):
        xymode = get_xy_mode(data.xdata, data.ydata)
        self.plot_data(data.xdata, data.ydata, xy_mode=xymode)
        if self._combo is True:
            self.combo.set_data(data)

            self.combo.signals.result.connect(partial(self.on_combo_change, data))


    def on_combo_change(self, data:ExpData|ProcData,
                       xylabels):
        xlabels = xylabels["xlabels"]
        ylabels = xylabels["ylabels"]
        if len(ylabels) < 1 or len(xlabels) < 1:
            current_plot = self.plots[self.stackview.currentIndex()]
            current_plot.clear_plot()
            return
        
        xdata = data.value_from_prop(dset =xlabels[0][0], val=xlabels[0][1])

        ydata = []
        for i in range(len(ylabels)):
            ydata.append(data.value_from_prop(dset=ylabels[i][0],
                                              val=ylabels[i][1]))

        if data.xy_mode == "single":
            self.plot_data(xdata, ydata, xy_mode="single", 
                        labels=([yl[1] for yl in ylabels]))
        else:
            if len(ylabels) == 1:
                xy_mode = get_xy_mode(xdata, np.array(ydata[0]))
                if xy_mode == "stack":
                    self.plot_data(xdata, np.array(ydata[0]),
                                xy_mode="stack")
                else:
                    self.plot_data(xdata, np.array(ydata[0]), xy_mode="multi")
            # what do if multi y, multi x?
            if xdata.ndim == 1:
                self.plot_data(xdata, ydata, xy_mode="multi", 
                               labels=ylabels)
            else:
                # clear?
                ...