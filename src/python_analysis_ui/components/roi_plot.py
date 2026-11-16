# roi plot for stacks of data.
from PySide6.QtWidgets import (QWidget, QLabel, QCheckBox, QComboBox, QHBoxLayout, QVBoxLayout,
                               QStackedWidget)
from PySide6.QtCore import Qt
from python_analysis_ui.utils.plotting import MplCanvas
from python_analysis_ui.utils.data import DataHolder, get_xy_mode
from .CheckableComboBox import CheckableComboBox
import numpy as np
from matplotlib.widgets import RectangleSelector
from matplotlib import ticker as tk

class RoiPlot(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.parent = parent
        self.data_holder = data_holder

        self.xdata = None
        self.ydata = None
    
        self.currentIndex = 0

        self.stacked = QStackedWidget(self)

        layout = QVBoxLayout()
        layout.addWidget(self.stacked)

        plot1d_widget = Plot1d()

        plotnd_widget = PlotNd()
        self.plots = [plot1d_widget, plotnd_widget]
        [self.stacked.addWidget(w) for w in self.plots]

        self.xcombo = CheckableComboBox(mode="Radio")
        self.xcombo.setDisabled(True)
        layout.addWidget(self.xcombo)
        self.setLayout(layout)

        self.xcombo.currentIndexChanged.connect(self.on_xdata_change)

    def change_visable_widget(self):
        if self.xdata is not None and self.ydata is not None:
            mode = get_xy_mode(self.xdata, self.ydata)
            if mode == "single":
                self.stacked.setCurrentIndex(0)
                self.currentIndex = 0
                self.xcombo.setDisabled(False)
            else:
                self.plots[1].mode = mode
                self.stacked.setCurrentIndex(1)
                self.currentIndex = 1
                self.xcombo.setDisabled(True)
            
    def on_xdata_change(self):
        xlabel = self.xcombo.getCheckedItems()
        if len(xlabel) < 1:
            self.plots[self.currentIndex].clear_plot()
            self.xdata = None
        else:
            xlabel = xlabel[0].text()
            if xlabel != "index":
                self.xdata = getattr(self.data_holder.data.auxData, xlabel)
            else:
                if self.ydata.ndim == 1:
                    self.xdata = np.arange(0, len(self.ydata), 1)
                else:
                    if self.xdata.ndim == 1:
                        self.xdata = np.arange(0, self.ydata.shape[1], 1)
                    else:
                        self.xdata = np.array([np.arange(0, self.ydata.shape[1], 1)]*self.ydata.shape[0])
        self.plots[self.currentIndex].update_xy(self.xdata, self.ydata)

    def set_data(self):
        
        self.xcombo.clear()
        
        if not hasattr(self.data_holder, "data"):
            self.xdata = None; self.ydata = None
            self.plots[self.currentIndex].clear_plot()

        xdata = ["energy", "index"]
        self.xcombo.addItems(xdata)
        idx = self.xcombo.findText("energy")
        self.xcombo.model().item(idx).setCheckState(Qt.CheckState.Checked)
        self.xcombo.setCurrentIndex(idx)

        self.ydata = self.data_holder.data.mu
        self.xdata = self.data_holder.data.energy

        self.change_visable_widget()

        self.plots[self.currentIndex].update_xy(self.xdata, self.ydata)


class Plot1d(QWidget):
    def __init__(self,):
        super().__init__()
        self.xdata = None
        self.ydata = None
        layout = QVBoxLayout()
        self.line_plot = MplCanvas(self)
        layout.addWidget(self.line_plot)
        self.setLayout(layout)

    def update_xy(self, xdata=None, ydata=None):
        self.xdata = xdata
        self.ydata = ydata
        self.plot_data()

    def clear_plot(self):
        self.line_plot.ax.clear()

    def plot_data(self):
        self.clear_plot()
        if self.xdata is not None and self.ydata is not None:
            self.line_plot.ax.plot(self.xdata, self.ydata)

        self.line_plot.draw_idle()

class PlotNd(QWidget):
    def __init__(self, mode=None):
        super().__init__()
        self.xdata = None
        self.ydata = None
        self.mode = mode

        layout = QHBoxLayout()
        self.line_plot = MplCanvas(self)
        self.img_plot = MplCanvas(self)
        [layout.addWidget(w) for w in [self.img_plot, self.line_plot]]

        self.roi_select = RectangleSelector(ax=self.img_plot.ax, onselect= self.on_roi_select,
                                        useblit=True, minspanx=1, minspany=1, spancoords="data",
                                        interactive=True, props={"edgecolor":"red", "alpha":0.2, "fill":False})

        self.setLayout(layout)

    def on_roi_select(self, eclick, erelease):
        y1, x1 = int(eclick.xdata), int(eclick.ydata)
        y2, x2 = int(erelease.xdata), int(erelease.ydata)

        if self.mode == "stack":
            xdata = self.xdata[x1:x2]
        else:
            xdata = self.xdata[y1:y2, x1:x2]
        ydata = self.ydata[y1:y2,x1:x2]
        self.plot_line_data(xdata, ydata)

    def clear_plot(self):
        self.line_plot.ax.clear()
        self.img_plot.ax.clear()

    def update_xy(self, xdata=None, ydata=None):
        self.xdata = xdata
        self.ydata = ydata
        self.plot_data()

    def plot_data(self):
        self.clear_plot()
        if self.xdata is None or self.ydata is None:
            return

        self.img_plot.ax.imshow(np.vstack((self.xdata, self.ydata)).T,
                                        vmin=self.ydata.min(), vmax=self.ydata.max(),
                                        aspect = "auto")
        

        if self.mode == "stack":
            self.line_plot.ax.plot(self.xdata, self.ydata.T)
        if self.mode == "multi":

            for i in range(self.xdata.shape[0]):
                self.line_plot.ax.plot(self.xdata[i,:], self.ydata[i,:])


        self.line_plot.draw_idle()
        self.img_plot.draw_idle()

    def plot_line_data(self, xdata, ydata):
        self.line_plot.ax.clear()
        if xdata is None or ydata is None: return

        if self.mode == "stack":
            self.line_plot.ax.plot(xdata, ydata.T)
        if self.mode == "multi":
            for i in range(xdata.shape[0]):
                self.line_plot.ax.plot(xdata[i,:], ydata[i,:])

        self.line_plot.draw_idle()