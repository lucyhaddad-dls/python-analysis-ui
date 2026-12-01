
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QStackedWidget, QPushButton, QComboBox)
from xas_toolbox.xas.corrections import pre_edge
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from xas_ui.model.data_utils import get_xy_mode

class PreEdgePlotter(QWidget):
    def __init__(self, data:ExpData|ProcData,
                  pre_order:int=None, post_order:int=None):
        super().__init__()

        self.signals = WorkerSignals()
        self.data = data

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(self.stackview)

        plot_1d_widget = PrePlot1d()
        plot_nd_widget = PrePlotROI()
        self.stackview.addWidget(plot_1d_widget)
        self.stackview.addWidget(plot_nd_widget)

        self.plots = [plot_1d_widget, plot_nd_widget]

        self.mode = data.xy_mode
        self._run_pre_edge(pre_order, post_order)

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        _layout = QHBoxLayout(); _layout.addWidget(QLabel("Pre-edge order"))
        combo_pre = QComboBox(); combo_pre.addItems(["0", "1", "2", "3"])
        if pre_order is not None:
            combo_pre.setCurrentText(str(pre_order))
        _layout.addWidget(combo_pre); tmp_layout.addLayout(_layout)
        _layout = QHBoxLayout(); _layout.addWidget(QLabel("Post-edge order"))
        combo_post = QComboBox(); combo_post.addItems(["0", "1", "2", "3"])
        if post_order is not None:
            combo_post.setCurrentText(str(post_order))
        _layout.addWidget(combo_post); tmp_layout.addLayout(_layout)

        self.params = [combo_pre, combo_post]
        run = QPushButton("Re-run")
        tmp_layout.addWidget(run)
        run.clicked.connect(self.run_pre_edge)

        save = QPushButton("Save Data")
        tmp_layout.addWidget(save)
        save.clicked.connect(self.on_save)


    def _run_pre_edge(self, pre_order:int=None, post_order:int=None):
        if self.mode != "multi":
            norm, flat, step, pre, post = pre_edge(x=self.data.xdata,
                                                y=self.data.ydata, output="Full",
                                            pre_order=pre_order, post_order=post_order)
        else:
            norm, flat, step, pre, post = [], [], [], [], []
            for i in range(self.data.xdata.shape[0]):
                nrm, flt, stp, pr, pst = pre_edge(x=self.data.xdata[i,:],
                                                y=self.data.ydata[i,:], output="Full",
                                                pre_order=pre_order, post_order=post_order)
                norm.append(nrm); flat.append(flt); step.append(stp); pre.append(pr); post.append(pst)

        self.result = {f"{val}": v for val, v in list(zip(["xdata", "ydata",
                                                "step", "pre",
                                                "post", "norm", "flat"],
                                                [self.data.xdata, self.data.ydata, 
                                                step, pre, post, norm, flat]))}
        self.result["pre_order"] = pre_order
        self.result["post_order"] = post_order

        self.set_plot_type()


    def run_pre_edge(self):
        pre = int(self.params[0].currentText())
        post = int(self.params[1].currentText())
        self._run_pre_edge(pre, post)
        self.set_plot_type()

    def set_plot_type(self):
        if self.mode == "single":
            self.stackview.setCurrentIndex(0)
        else:
            self.stackview.setCurrentIndex(1)

        self.plots[self.stackview.currentIndex()].plot_data(self.result)

    def on_save(self):
        result:ProcessingResult = {"data": {"xdata":self.result["xdata"], "ydata":self.result["ydata"]},
                                   "info": {"name": "pre edge", "parameters":{"pre_order": self.result["pre_order"],
                                                                              "post_order": self.result["post_order"]}},
                                    "meta": {"norm": self.result["norm"], "flat": self.result["flat"], "step": self.result["step"],
                                             "pre": self.result["pre"], "post": self.result["post"]},
                                    "name": "", 
                                    "overwrite":""}
        self.signals.result.emit(result)
        self.signals.finished.emit()
        self.close()


from ...plotting.base_canvas import BaseCanvas

class PrePlot1d(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.setLayout(layout)

        self.plot = BaseCanvas()
        subfigs = self.plot.fig.subfigures(1, 2, wspace=0.07,
                        hspace=0.07, width_ratios=[1.5, 1])
        self.ax = subfigs[0].subplots(1)
        self.ax1 = subfigs[1].subplots(2, 1)
        self.ax1[0].set_title("$\mu_{norm}(E)$")
        self.ax1[1].set_title("$\mu_{flat}(E)$")

        layout.addWidget(self.plot)

    def plot_data(self, data:dict):

        self.plot.fig.clear()
        subfigs = self.plot.fig.subfigures(1, 2, wspace=0.07,
                    hspace=0.07, width_ratios=[1.5, 1])
        self.ax = subfigs[0].subplots(1)
        self.ax1 = subfigs[1].subplots(2, 1)
        self.ax1[0].set_title("$\mu_{norm}(E)$")
        self.ax1[1].set_title("$\mu_{flat}(E)$")
        
        self.mode = get_xy_mode(data["xdata"], data["ydata"])
        
        if self.mode == "single":
            self.plot_single_data(data)
        else:
            self.plot_multi_data(data)

        self.ax1[0].set_title("$\mu_{norm}(E)$")
        self.ax1[1].set_title("$\mu_{flat}(E)$")
        self.plot.draw_idle()

    def plot_single_data(self, data:dict):
        self.ax.set_title(f"Calculated Edge-Step = {round(data['step'], 3)}")
        self.ax.legend()
        x = data["xdata"]; y = data["ydata"]
        pre = data["pre"]; post = data["post"]
        flat = data["flat"]; norm = data["norm"]

        self.ax.plot(x, y, label="$\mu(E)$")
        self.ax.plot(x, pre, "--", label="$\mu_{pre}(E)$")
        self.ax.plot(x, post, "--", label="$\mu_{post}(E)$")

        self.ax1[0].plot(x, norm)
        self.ax1[1].plot(x, flat)

    def plot_multi_data(self, data:dict):
        x = data["xdata"]; y = data["ydata"]
        pre = data["pre"]; post = data["post"]
        flat = data["flat"]; norm = data["norm"]

        if self.mode == "stack":
            line1 = self.ax.plot(x, y.T)
            line2 = self.ax.plot(x, pre.T, "--")
            line3 = self.ax.plot(x, post.T, "--")
            self.ax1[0].plot(x, norm.T)
            self.ax1[1].plot(x, flat.T)
        else:
            for i in range(len(x)):
                line1 = self.ax.plot(x[i], y[i])
                line2 = self.ax.plot(x[i], pre[i], "--")
                line3 = self.ax.plot(x[i], post[i], "--")
                self.ax1[1].plot(x[i], flat[i])
                self.ax1[0].plot(x[i], norm[i])

        self.ax.get_lines()[0].set_label("$\mu(E)$")
        line2[0].set_label("$\mu_{pre}(E)$")
        line3[0].set_label("$\mu_{post}(E)$")
        self.ax.legend()

from ...plotting.image_plot import RoiCanvas

class PrePlotROI(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout()
        self.setLayout(layout)

        self.line_plot = PrePlot1d()
        self.img_plot = RoiCanvas(self, on_roi_change=self.on_roi_change)
        [layout.addWidget(w) for w in [self.img_plot, self.line_plot]]

    def plot_data(self, data:dict):
        self.data = data
        self.mode = get_xy_mode(self.data["xdata"], self.data["ydata"])
        self.img_plot.plot_data(data["xdata"], data["ydata"], self.mode)
        self.line_plot.plot_data(data)

    def on_roi_change(self, eclick, erelease):
       
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)
        
        if self.mode == "stack":
            x = self.data["xdata"][x1:x2]
            y = self.data["ydata"][y1:y2, x1:x2]
            pre = self.data["pre"][y1:y2, x1:x2]
            post = self.data["post"][y1:y2, x1:x2]
            norm = self.data["norm"][y1:y2, x1:x2]
            flat = self.data["flat"][y1:y2, x1:x2]
                    
        else:
            x = [self.data["xdata"][i][x1:x2] for i in range(y1, y2-1)]
            y = [self.data["ydata"][i][x1:x2] for i in range(y1, y2-1)]
            pre = [self.data["pre"][i][x1:x2] for i in range(y1, y2-1)]
            post = [self.data["post"][i][x1:x2] for i in range(y1, y2-1)]
            norm = [self.data["norm"][i][x1:x2] for i in range(y1, y2-1)]
            flat = [self.data["flat"][i][x1:x2] for i in range(y1, y2-1)]
        
        data = {"xdata":x, "ydata":y, "pre":pre, "post":post,
                 "norm":norm, "flat":flat}
                
        self.line_plot.plot_data(data)