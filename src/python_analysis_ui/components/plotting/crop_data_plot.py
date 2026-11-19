from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QComboBox,
                               QLabel, QDialog, QDialogButtonBox)
from xas_toolbox.io import XasMeasurement
from .line_plot import LineCanvas
from .image_plot import RoiCanvas
from typing import Literal
from matplotlib.widgets import SpanSelector
from python_analysis_ui.utils.data import get_xy_mode
import numpy as np
from ..save_data_dialog import NameSampleDialog
from python_analysis_ui.utils.data import make_new_spectrum
from python_analysis_ui.utils.__xas_toolbox import crop_xy #hack for now.

class CropData1dPlot(QDialog):
    def __init__(self, data:XasMeasurement, xlabel:str,
                 ylabel:str,parent=None,
                 base = None):
        super().__init__()
        self.parent = parent
        self.data = data
        self.update_view = base.update_widgets
        self.proc_data = base.proc_data

        self.x = data._get_value(xlabel)
        self.y = getattr(data, ylabel)

        self.xrange = None
        layout = QVBoxLayout(); self.setLayout(layout)
        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        initial_plot = LineCanvas(self)
        crop_plot = LineCanvas(self)
        self.plots = [initial_plot, crop_plot]
        [tmp_layout.addWidget(w) for w in self.plots]
        [plot.plot_data(self.x, self.y) for plot in self.plots]


        # add a SpanSelector to plot 1:
        self.range_slider = SpanSelector(ax=initial_plot.ax, 
                                         onselect = self.on_range_select,
                                         direction="horizontal",
                                         useblit=True,
                                         props={"alpha":0.5, "facecolor":"tab:purple"},
                                         interactive=True,)
        initial_plot.ax.set_xlim(self.x[0]-10, self.x[-1]+10)
        initial_plot.draw_idle()

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        layout.addWidget(buttons)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)

    def on_range_select(self, xmin, xmax):
        i0, i1 = np.searchsorted(self.x, (xmin, xmax))
        i1 = min(len(self.x)-1, i1)
        self.xrange = (i0, i1)
        x = self.x[i0:i1]; y = self.y[i0:i1]
        self.plots[1].clear_plot()
        self.plots[1].plot_data(x, y)    

    def _accept(self):
        x, y = crop_xy(self.x, self.y, self.xrange, mode="index")
        self.new_measurement = make_new_spectrum(x=x, y=y,
                                                  original_data=self.data)
        self.window = NameSampleDialog(on_save=self.on_save, 
                                       parent=self, update_view=self.update_view)
        self.window.show()
        self.accept()

    def on_save(self, name:str):
        self.proc_data.add_data(self.new_measurement, name)

class CropDataNdPlot(QDialog):
    def __init__(self, data:XasMeasurement,
                 xlabel:str, ylabel:str,
                 parent=None, base=None):
        super().__init__()
        self.parent = parent
        self.update_view = base.update_widgets
        self.proc_data = base.proc_data
        self.data = data
        self.x = data._get_value(xlabel)
        self.y = getattr(data, ylabel)

        self.data_mode = get_xy_mode(self.x, self.y)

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
        img_plot.plot_data(self.x, self.y, xlabel, ylabel)
        line_plot.plot_data(self.x, self.y, xlabel, ylabel)
        self.plots = [img_plot, line_plot]
        [tmp_layout.addWidget(w) for w in self.plots]

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        layout.addWidget(buttons)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)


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
        self.plots[1].plot_data(x, y)

    def on_combo_change(self):
        mode = self.mode_combo.currentIndex()
        if mode == 0:
            self.crop_mode = "1d"
        if mode == 1:
            self.crop_mode = "2d"

        self.plots[1].clear_plot()
        self.plots[1].plot_data(self.x, self.y)

    def _accept(self):
        if self.crop_mode == "1d":
            x, y = crop_xy(self.x, self.y, self.xrange, mode="index")
        else:
            if self.data_mode == "stack":
                x, y = crop_xy(self.x[self.yrange[0]:self.yrange[1],:],
                               self.y[self.yrange[0],self.yrange[1], :],
                               self.xrange, mode="index")
            if self.data_mode == "multi":
                x, y = [], []
                for i in range(self.yrange[0], self.yrange[-1]):
                    xi, yi = crop_xy(self.x[i],self.y[i], self.xrange, "index")
                    x.append(xi); y.append(yi)

        self.new_measurement = make_new_spectrum(x=x, y=y,
                                                  original_data=self.data)
        self.window = NameSampleDialog(on_save=self.on_save, 
                                       parent=self, update_view=self.update_view)
        self.window.show()
        self.accept()

    def on_save(self, name:str):
        self.proc_data.add_data(self.new_measurement, name)