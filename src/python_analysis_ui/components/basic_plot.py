from python_analysis_ui.utils.plotting import Canvas1d, NavigationToolbar2QT
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, QComboBox,
                               QCheckBox)
from python_analysis_ui.utils.data import DataHolder, get_xy_mode
from .CheckableComboBox import CheckableComboBox
from PySide6.QtCore import Qt
import numpy as np
from matplotlib import ticker as tk

class DataPlotter(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.parent = parent
        self.data_holder = data_holder

        self.xdata = None
        self.ydata = None

        self._plot_image:bool = False

        layout = QVBoxLayout()
        self.canvas = Canvas1d(self,)
        toolbar = NavigationToolbar2QT(self.canvas)
        layout.addWidget(toolbar)
        layout.addWidget(self.canvas)
        self.setLayout(layout)

        self.xcombo = CheckableComboBox(mode="Radio")
        self.image_checkbox = QCheckBox("Plot as Image?")
        self.image_checkbox.setDisabled(True)
        layout_tmp = QHBoxLayout()
        [layout_tmp.addWidget(w) for w in [self.xcombo, self.image_checkbox]]
        layout.addLayout(layout_tmp)

        self.image_checkbox.checkStateChanged.connect(self.on_plot_image)
        self.xcombo.currentIndexChanged.connect(self.on_xdata_change)


    def on_plot_image(self):
        if self.image_checkbox.checkState() == Qt.CheckState.Checked:
            self._plot_image = True
        else:
            self._plot_image = False 
        self.plot()

    def set_data(self):
        self.xcombo.clear()

        if hasattr(self.data_holder, "data"):
            xdata = self.data_holder.check_available_datasets("auxillary")
            xdata = [x[0] for x in xdata]
            # do this later.
            # ydata = self.data_holder.check_available_datasets("transmission") + self.data_holder.check_available_datasets("fluorescence")
        else:
            self.xdata = None
            self.ydata = None
            return

        self.xcombo.addItems(xdata)
        idx = self.xcombo.findText("energy")
        self.xcombo.model().item(idx).setCheckState(Qt.CheckState.Checked)

        self.xcombo.setCurrentIndex(idx)
        self.ydata = self.data_holder.data.mu
        self.xdata = self.data_holder.data.energy
        mode = get_xy_mode(self.xdata, self.ydata)
        if mode == "stack":
            self.image_checkbox.setDisabled(False)
        else:
            self.image_checkbox.setDisabled(True)

        self.plot()

    def on_xdata_change(self):
        xlabel = self.xcombo.getCheckedItems()
        if len(xlabel) < 1:
            self.clear_plot()
        else:
            xlabel = xlabel[0].text()
            self.xdata = self.data_holder.data.auxData._get_value(xlabel)
            self.plot()

    def plot(self):
        self.clear_plot()
        mode = get_xy_mode(self.xdata, self.ydata)
        if mode == "single": self.plot_1d()
        if mode == "multi": self.plot_multi()
        else:
            if self._plot_image == False:
                self.plot_stack()
            else:
                self.plot_image()
    
    def clear_plot(self):
        self.canvas.ax.clear()
        # self.canvas.fig.clear()
        # self.canvas.ax = self.canvas.fig.add_subplot(111)

    def plot_1d(self):
        self.canvas.ax.plot(self.xdata, self.ydata)
        self.canvas.draw_idle()

    def plot_multi(self):
        for i in range(self.xdata.shape[0]):
            self.canvas.ax.plot(self.xdata[i,:], self.ydata[i,:])
        self.canvas.draw_idle()

    def plot_stack(self):
        self.canvas.ax.plot(self.xdata, self.ydata.T)
        self.canvas.draw_idle()

    def plot_image(self):
        self.canvas.ax.imshow(np.vstack((self.xdata, self.ydata)), 
                    vmin=self.ydata.min(), vmax=self.ydata.max(),
                    aspect="auto")
        self.canvas.ax.yaxis.set_major_locator(tk.MultipleLocator(self.ydata.shape[0]/10))
        self.canvas.draw_idle()
            