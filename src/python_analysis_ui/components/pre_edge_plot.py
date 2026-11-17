# plot to show pre-edge bkg + detected edge-jumps for data.
from PySide6.QtWidgets import *
from python_analysis_ui.utils.plotting import MplCanvas
import numpy as np
from python_analysis_ui.utils.data import DataHolder, get_xy_mode
from xas_toolbox.xas.corrections import pre_edge
from matplotlib.widgets import RectangleSelector

class PreEdgePlot(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None,
                 pre_order:int=None, post_order:int=None):
        super().__init__()
        self.parent = parent
        self.data_holder = data_holder

        norm, flat, step, pre, post = pre_edge(x=self.data_holder.data.energy,
                                                y=self.data_holder.data.mu, output="Full",
                                                     pre_order=pre_order, post_order=post_order)

        self.data = {f"{val}": v for val, v in list(zip(["x", "y",
                                               "step", "pre",
                                               "post", "norm", "flat"],
                                               [self.data_holder.data.energy, self.data_holder.data.mu, 
                                                step, pre, post, norm, flat]))}

        layout = QVBoxLayout()
        self.stacked = QStackedWidget()
        layout.addWidget(self.stacked)
        self.setLayout(layout)

        plot1d = Plot1d(data=self.data)
        plotnd = PlotNd()
        self.plots = [plot1d, plotnd]
        [self.stacked.addWidget(p) for p in self.plots]

        self.plots[self.stacked.currentIndex()].plot_data()

        save_button = QPushButton("Accept Current Data")

        close_button = QPushButton("Close and Edit")
        close_button.clicked.connect(self.close)
        b_layout = QHBoxLayout()
        [b_layout.addWidget(b) for b in [save_button, close_button]]
        layout.addLayout(b_layout)

    def change_visable_widget(self):
        mode = get_xy_mode(self.data["x"], self.data["y"])
        if mode == "single":
            self.stacked.setCurrentIndex(0)
        else:
            self.stacked.setCurrentIndex(1)

        self.plots[self.stacked.currentIndex()].plot_data()


class Plot1d(QWidget):
    def __init__(self, data):
        super().__init__()
        self.data = data
        layout = QVBoxLayout()
        self.line_plot = MplCanvas(self)
        layout.addWidget(self.line_plot)
        self.setLayout(layout)

    def clear_plot(self):
        self.line_plot.fig.clear()

    def plot_data(self):
        self.clear_plot()
    
        if self.data is not None:
            subfigs = self.line_plot.fig.subfigures(1, 2, wspace=0.07, hspace=0.07,
                                                     width_ratios=[1.5, 1])
            ax = subfigs[0].subplots(1)
            ax1 = subfigs[1].subplots(2, 1)

            x = self.data["x"]; y = self.data["y"]
            pre = self.data["pre"]; post = self.data["post"]
            ax.plot(x, y, label="$\mu(E)$")
            ax.plot(x, pre, "--", label="$\mu_{pre}(E)$")
            ax.plot(x, post, "--", label="$\mu_{post}(E)$")
            ax.set_title(f"Calculated Edge-Step = {round(self.data['step'], 3)}")
            ax.legend()

            ax1[0].set_title("$\mu_{norm}(E)$")
            ax1[0].plot(x, self.data["norm"])
            ax1[1].set_title("$\mu_{flat}(E)$")
            ax1[1].plot(x, self.data["flat"])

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