
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                              QStackedWidget)
from .line_plot import LinePlot
from .roi_widget import RoiWidget
from .plot_controller import PlotController
from .plot_combo_widget import PlotComboWidget
from xas_ui.model.data_model import ExpData, ProcData
from functools import partial

class PlotWidget(QWidget):
    def __init__(self, use_combo:bool=False,
                 parent=None):
        super().__init__()
        self.parent = parent
        self._use_combo = use_combo

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)

        plot1d = LinePlot(self); plotnd = RoiWidget(self)
        self.plots:list[LinePlot, RoiWidget] = [plot1d, plotnd]
        layout.addWidget(self.stackview)

        [self.stackview.addWidget(w) for w in self.plots]
        if use_combo is True:
            self.combo = PlotComboWidget()
            layout.addWidget(self.combo)

    def set_data(self, data:ExpData|ProcData):

        plotdata = PlotController(x=data.xdata,
                                  y=data.ydata,
                                  line_labels=None,
                                  xlabel=data.xlabel,
                                  ylabel=data.ylabel)
        self.plot_data(plotdata)
        if self._use_combo is True:
            self.combo.set_data(data)
            self.combo.signals.result.connect(partial(self.on_combo_change, plotdata))

    def plot_data(self, data:PlotController):
        if data.xy_mode == "single":
            self.stackview.setCurrentIndex(0)
            if self._use_combo is True:
                self.combo.y_combo.mode = "default"
        else:
            self.stackview.setCurrentIndex(1)
            if self._use_combo is True:
                self.combo.y_combo.mode = "radio"

        current_plot = self.plots[self.stackview.currentIndex()]
        current_plot.plot_data(data)

    def on_combo_change(self, data:ExpData|ProcData, xylabels):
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
            plotdata = PlotController(xdata, ydata,
                                      ylabels,
                                      data.xlabel,
                                      data.ylabel)
        else:
            plotdata = PlotController(xdata, ydata[0], line_labels=None,
                                      xlabel=data.xlabel, ylabel=data.ylabel)
            
        self.plot_data(plotdata)