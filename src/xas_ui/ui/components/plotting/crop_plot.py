from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QComboBox,
                               QDialogButtonBox, QStackedWidget)
from .line_plot import LinePlot
from .roi_plot import RoiPlot
from matplotlib.widgets import SpanSelector
from xas_ui.misc.__xas_toolbox import crop_xy # hack for now,
from typing import Literal
from .plot_controller import PlotController
from xas_ui.model.data_model import ExpData, ProcData, ProcessingResult
from xas_ui.ui.components.name_data_dialog import NameDataDialog
from xas_ui.misc.signal_utils import WorkerSignals
import numpy as np
from functools import partial

class CropDataPlot(QWidget):
    def __init__(self,
                 parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        self.setGeometry(300, 500, 500, 500)
        self.xrange = None
        self.data = None
        
        layout = QVBoxLayout(); self.setLayout(layout)

        self.stackview = QStackedWidget(self)
        singleplot = CropPlotSingle()
        stackplot = CropPlotStack()
        self.plots: list[CropPlotSingle, CropPlotStack] = [singleplot, stackplot]
        layout.addWidget(self.stackview)
        [self.stackview.addWidget(w) for w in self.plots]

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        layout.addWidget(buttons)
        buttons.rejected.connect(self.close)
        buttons.accepted.connect(self._accept)

    def set_data(self, data:ExpData|ProcData):
        if isinstance(data, ExpData):
            self._meta = {}
            for k, v in data.data.meta.__dict__.items():
                if k[0] == "_":
                    self._meta[k[1:]] = v
        else:
            self._meta = data.metadata

        self.plotdata = PlotController(x=data.xdata,
                            y=data.ydata,
                            line_labels=None,
                            xlabel=data.xlabel,
                            ylabel=data.ylabel)
        if self.plotdata.xy_mode == "single":
            self.stackview.setCurrentIndex(0)
        else:
            self.stackview.setCurrentIndex(1)

    def plot_data(self):
        if self.stackview.currentIndex() == 1:
            self.plots[1].mode_combo.setCurrentIndex(0)
        self.plots[self.stackview.currentIndex()].plot_data(self.plotdata)
        self.plots[self.stackview.currentIndex()].rangeChanged.result.connect(self.on_range_changed)

    def _accept(self):
        plot = self.plots[self.stackview.currentIndex()]
        if self.xrange is not None:
            x, y = crop_xy(plot.data.x, 
                        plot.data.y, 
                        self.xrange, mode="index")
        else:
            x = plot.data.x; y = plot.data.y

        # make a ProcessingResult object.
        result: ProcessingResult = {"data":{"xdata":x, "ydata":y},
                                    "info":{"name":"Crop Data", 
                                            "parameters":{"xrange":self.xrange}},
                                    "meta": self._meta,
                                    "name": None,
                                    "overwrite": False
                                }

        self.win = NameDataDialog(on_save=partial(self.on_save, result))
        self.win.show()

    def on_save(self, result:ProcessingResult, name:str):
        result["name"] = name
        self.signals.result.emit(result)
        self.close()

    def on_range_changed(self, vals:tuple[int|float, int|float]):
        self.xrange = vals


class CropPlotSingle(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.rangeChanged = WorkerSignals()

        layout = QHBoxLayout(); self.setLayout(layout)
        initial_plot = LinePlot()
        cropped_plot = LinePlot()
        self.plots:list[LinePlot, LinePlot] = [initial_plot, cropped_plot]
        [layout.addWidget(w) for w in self.plots]

        self.range_slider = SpanSelector(ax=initial_plot.ax, onselect=self.on_range_select,
                                         direction="horizontal", useblit=True, interactive=True,
                                         props={"alpha":0.5, "facecolor":"tab:purple"})

    def plot_data(self, data:PlotController):
        self.data = data

        for plot in self.plots: plot.plot_data(data)
        self.plots[0].ax.set_xlim(data.x[0]-10,data.x[-1]+10)
        self.plots[0].draw_idle()

    def on_range_select(self, xmin, xmax):
        i0, i1 = np.searchsorted(self.data.x, (xmin, xmax))
        i1 = min(len(self.data.x)-1, i1)

        data = PlotController(x = self.data.x[i0:i1], 
                        y = self.data.y[i0:i1],
                        line_labels=self.data.line_labels,
                        xlabel=self.data.xlabel, ylabel=self.data.ylabel)
        self.plots[1].clear_plot()
        self.plots[1].plot_data(data)

        self.rangeChanged.result.emit((i0, i1))
        self.rangeChanged.finished.emit()


class CropPlotStack(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.rangeChanged = WorkerSignals()
        self.crop_mode:Literal["1d", "2d"] = "1d"

        layout = QVBoxLayout(); self.setLayout(layout)
        plot_layout = QHBoxLayout(); layout.addLayout(plot_layout)
        self.mode_combo = QComboBox(); layout.addWidget(self.mode_combo)
        self.mode_combo.addItems(["Crop by Range", "Crop to 2d Region"])
        self.mode_combo.setCurrentIndex(0)
        self.mode_combo.currentIndexChanged.connect(self.on_combo_change)

        line_plot = LinePlot()
        img_plot = RoiPlot(self.on_roi_change)
        self.plots:list[LinePlot, RoiPlot] = [img_plot, line_plot]
        [plot_layout.addWidget(w) for w in self.plots]

    def plot_data(self, data:PlotController):
        self.data = data
        self.crop_data = data
        for p in self.plots:
            p.plot_data(data)

    def on_combo_change(self):
        mode = self.mode_combo.currentIndex()
        if mode == 0: self.crop_mode = "1d"
        else: self.crop_mode = "2d"

        self.plots[1].clear_plot()
        self.plots[1].plot_data(self.data)

    def on_roi_change(self, eclick, erelease):
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)

        if y1 == y2: y2 +=1
        if x1 == x2: x2 +=1

        if self.data.xy_mode == "stack":
            x = self.data.x[x1:x2]
            if self.crop_mode == "1d":
                y = self.data.y[:, x1:x2]
            if self.crop_mode == "2d":
                y = self.data.y[y1:y2, x1:x2]

        if self.data.xy_mode == "multi":
            if self.crop_mode == "1d":
                x = [xi[x1:x2] for xi in self.data.x]
                y = [yi[x1:x2] for yi in self.data.y]
            if self.crop_mode == "2d":
                x = [self.data.x[i][x1:x2] for i in range(y1, y2)]
                y = [self.data.y[i][x1:x2] for i in range(y1, y2)]

        xrange = (x1, x2)
        yrange = (y1, y2)

        data = PlotController(x, y, self.data.line_labels,
                              self.data.xlabel, self.data.ylabel)

        self.plots[1].clear_plot()
        self.plots[1].plot_data(data)

        if self.crop_mode == "1d":
            self.rangeChanged.result.emit(xrange)
        else:
            self.rangeChanged.result.emit([xrange, yrange])
        self.rangeChanged.finished.emit()

 