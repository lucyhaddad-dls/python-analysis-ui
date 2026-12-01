from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QComboBox,
                               QLabel, QDialog, QDialogButtonBox)
from ...plotting.line_canvas import LineCanvas
from ...plotting.image_plot import RoiCanvas
from typing import Literal
from matplotlib.widgets import SpanSelector
import numpy as np
from xas_ui.model.__xas_toolbox import crop_xy
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData, ProcessingResult

class CropData1dPlot(QDialog):
    def __init__(self):
        super().__init__()
        self.signals = WorkerSignals()

        self.xrange = None
        layout = QVBoxLayout(); self.setLayout(layout)
        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        initial_plot = LineCanvas(self)
        crop_plot = LineCanvas(self)
        self.plots = [initial_plot, crop_plot]
        [tmp_layout.addWidget(w) for w in self.plots]
        
        # add a SpanSelector to plot 1:
        self.range_slider = SpanSelector(ax=initial_plot.ax, 
                                         onselect = self.on_range_select,
                                         direction="horizontal",
                                         useblit=True,
                                         props={"alpha":0.5, "facecolor":"tab:purple"},
                                         interactive=True,)

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        layout.addWidget(buttons)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)

    def set_data(self, data:ExpData|ProcData):
        if isinstance(data, ProcData):
            self.meta = data.metadata
        else: self.meta = {}
        self.x = data.xdata
        self.y = data.ydata
        self.xy_mode = data.xy_mode
        self.plots[0].ax.set_xlim(self.x[0]-10, self.x[-1]+10)
        self.plots[0].draw_idle()
        
        [plot.plot_data(self.x, self.y, self.xy_mode) for plot in self.plots]

    def on_range_select(self, xmin, xmax):
        i0, i1 = np.searchsorted(self.x, (xmin, xmax))
        i1 = min(len(self.x)-1, i1)
        self.xrange = (i0, i1)
        x = self.x[i0:i1]; y = self.y[i0:i1]
        self.plots[1].clear_plot()
        self.plots[1].plot_data(x, y, self.xy_mode)    

    def _accept(self):
        x, y = crop_xy(self.x, self.y, self.xrange, mode="index")

        result: ProcessingResult = {"data": {"xdata": x, "ydata": y},
                                    "info": {"name": "crop data", 
                                    "parameters": {"mode":"index", "bounds": self.xrange}},
                                    "meta": self.meta,
                                    "name": "",
                                    "overwrite":""}


        self.signals.result.emit(result)
        self.signals.finished.emit()
        self.accept()

class CropDataNdPlot(QDialog):
    def __init__(self, parent=None):
        super().__init__()
     
        self.signals = WorkerSignals()

        self.crop_mode:Literal["1d", "2d"] = "1d"

        self.xrange = None
        self.yrange = None

        layout = QVBoxLayout(); self.setLayout(layout)
        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        self.mode_combo = QComboBox()
        layout.addWidget(self.mode_combo)
        self.mode_combo.addItems(["Crop by Range", "Crop to Region"])
        self.mode_combo.setCurrentIndex(0)
        self.mode_combo.currentIndexChanged.connect(self.on_combo_change)

        line_plot = LineCanvas(self)
        img_plot = RoiCanvas(self, self.on_roi_change)
        
        self.plots = [img_plot, line_plot]
        [tmp_layout.addWidget(w) for w in self.plots]

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        layout.addWidget(buttons)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)

    def set_data(self, data:ExpData|ProcData):
        if isinstance(data, ProcData):
            self.meta = data.metadata
        else:
            self.meta = {}

        self.data_mode = data.xy_mode
        self.x = data.xdata
        self.y = data.ydata

        [plot.plot_data(self.x, self.y, self.data_mode) for plot in self.plots]

    def on_roi_change(self, eclick, erelease):

        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)

        if y1 == y2:
            y2 += 1
        if x1 == x2:
            x2 += 1

        if self.data_mode == "stack":
            x = self.x[x1:x2]
            if self.crop_mode == "1d":
                y = self.y[:, x1:x2]
            if self.crop_mode == "2d":
                y = self.y[y1:y2, x1:x2]

        if self.data_mode == "multi":
            if self.crop_mode == "1d":
                x = [xi[x1:x2] for xi in self.x]
                y = [yi[x1:x2] for yi in self.y]
            if self.crop_mode == "2d":
                x = [self.x[i][x1:x2] for i in range(y1, y2)]
                y = [self.y[i][x1:x2] for i in range(y1, y2)]

        self.xrange = (x1, x2)
        self.yrange = (y1, y2)
        self.plots[1].clear_plot()
        self.plots[1].plot_data(x, y, self.data_mode)

    def on_combo_change(self):
        mode = self.mode_combo.currentIndex()
        if mode == 0:
            self.crop_mode = "1d"
        if mode == 1:
            self.crop_mode = "2d"

        self.plots[1].clear_plot()
        self.plots[1].plot_data(self.x, self.y, self.data_mode)

    def _accept(self):
        if self.crop_mode == "1d":
            x, y = crop_xy(self.x, self.y, self.xrange, mode="index")
        else:
            if self.data_mode == "stack":
                x, y = crop_xy(self.x[self.yrange[0]:self.yrange[1]],
                               self.y[self.yrange[0]:self.yrange[1], :],
                               self.xrange, mode="index")
                
            if self.data_mode == "multi":
                x, y = [], []
                for i in range(self.yrange[0], self.yrange[-1]):
                    xi, yi = crop_xy(self.x[i],self.y[i], self.xrange, "index")
                    x.append(xi); y.append(yi)
                x = np.array(x); y = np.array(y)
        result: ProcessingResult = {"data": {"xdata":x, "ydata":y},
                                    "info": {"name": "crop data",
                                    "parameters": {"mode":"index", 
                                        "bounds": self.xrange}},
                                    "meta": self.meta,
                                     "name": "",
                                     "overwrite":""}
        self.signals.result.emit(result)
        self.signals.finished.emit()
        self.accept()