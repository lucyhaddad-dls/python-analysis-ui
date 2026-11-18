# plot to show pre-edge bkg + detected edge-jumps for data.
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QStackedWidget, QPushButton)
from python_analysis_ui.plotting.mpl_canvas import MplCanvas
import numpy as np
from python_analysis_ui.utils.data import DataHolder, get_xy_mode
from xas_toolbox.xas.corrections import pre_edge
from matplotlib.widgets import RectangleSelector


# change this to use new compnents!


class PreEdgePlot(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None,
                 pre_order:int=None, post_order:int=None):
        super().__init__()
        self.parent = parent
        self.data_holder = data_holder
        self.mode = get_xy_mode(self.data_holder.data.energy, 
                                self.data_holder.data.mu)
        if self.mode != "multi":
            norm, flat, step, pre, post = pre_edge(x=self.data_holder.data.energy,
                                                y=self.data_holder.data.mu, output="Full",
                                                     pre_order=pre_order, post_order=post_order)
        else:
            norm, flat, step, pre, post = [], [], [], [], []
            for i in range(self.data_holder.data.energy.shape[0]):
                nrm, flt, stp, pr, pst = pre_edge(x=self.data_holder.data.energy[i,:],
                                                y=self.data_holder.data.mu[i,:], output="Full",
                                                     pre_order=pre_order, post_order=post_order)
                norm.append(nrm); flat.append(flt); step.append(stp); pre.append(pr); post.append(pst)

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
        plotnd = PlotNd(data=self.data, mode=self.mode)
        self.plots = [plot1d, plotnd]
        [self.stacked.addWidget(p) for p in self.plots]

        save_button = QPushButton("Accept Current Data")

        close_button = QPushButton("Close and Edit")
        close_button.clicked.connect(self.close)
        b_layout = QHBoxLayout()
        [b_layout.addWidget(b) for b in [save_button, close_button]]
        layout.addLayout(b_layout)

        self.change_visable_widget()

    def change_visable_widget(self):
        self.mode = get_xy_mode(self.data["x"], self.data["y"])
        if self.mode == "single":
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
    def __init__(self, data, mode=None):
        super().__init__()
        self.data = data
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
            xdata = self.data["x"][x1:x2]
        else:
            xdata = self.data["x"][y1:y2, x1:x2]

        ydata = self.data["y"][y1:y2,x1:x2]
        norm = self.data["norm"][y1:y2,x1:x2]
        flat = self.data["flat"][y1:y2,x1:x2]
        pre = self.data["pre"][y1:y2,x1:x2]
        post = self.data["post"][y1:y2,x1:x2]
        self.plot_line_data(xdata, ydata, pre, post, norm, flat)

    def clear_plot(self):
        self.img_plot.ax.clear()
        self.line_plot.fig.clear()

    def plot_data(self):
        self.clear_plot()
        if self.data is None:
            return

        self.img_plot.ax.imshow(np.vstack((self.data["x"], self.data["y"])).T,
                                        vmin=self.data["y"].min(), vmax=self.data["y"].max(),
                                        aspect = "auto")
        

        if self.mode == "stack":
            self.line_plot.ax.plot(self.data["x"], self.data["y"].T)
        if self.mode == "multi":
            for i in range(self.data["x"].shape[0]):
                self.line_plot.ax.plot(self.data["x"][i,:], self.data["y"][i,:])

        self.line_plot.draw_idle()
        self.img_plot.draw_idle()

    def plot_line_data(self, xdata, ydata, pre, post, norm, flat):
        self.line_plot.fig.clear()
        subfigs = self.line_plot.fig.subfigures(1, 2, wspace=0.07, hspace=0.07,
                                                             width_ratios=[1.5, 1])
        ax = subfigs[0].subplots(1)
        ax1 = subfigs[1].subplots(2, 1)

        if self.mode == "stack":
            line1 = ax.plot(xdata, ydata.T)
            line2 = ax.plot(xdata, pre.T, "--")
            line3 = ax.plot(xdata, post.T, "--")
            ax1[0].plot(xdata, norm.T)
            ax1[1].plot(xdata, flat.T)
        if self.mode == "multi":
            for i in range(xdata.shape[0]):
                line1 = ax.plot(xdata[i,:], ydata[i,:])
                line2 = ax.plot(xdata[i,:], pre[i,:], "--")
                line3 = ax.plot(xdata[i,:], post[i,:], "--")
                ax1[1].plot(xdata[i,:], flat[i,:])
                ax1[0].plot(xdata[i,:], norm[i,:])

        line1[0].set_label("$\mu(E)$")
        line2[0].set_label("$\mu_{pre}(E)$")
        line3[0].set_label("$\mu_{post}(E)$")

        ax1[0].set_title("$\mu_{norm}(E)$")
        ax1[1].set_title("$\mu_{flat}(E)$")

        ax.legend()
        self.line_plot.draw_idle()
