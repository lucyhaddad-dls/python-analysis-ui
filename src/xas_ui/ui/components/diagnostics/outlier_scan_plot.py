from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QCheckBox
                               )
from PySide6.QtCore import Qt
import numpy as np
from xas_ui.ui.plotting.line_canvas import LineCanvas
from xas_ui.ui.plotting.base_canvas import BaseCanvas
from typing import Literal
from functools import partial
from xas_ui.model.model import ProcessingResult


class OutlierScansPlot(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.result = None; self.ydata = None

        self.parent = parent

        layout = QHBoxLayout(); self.setLayout(layout)

        self._lhs_median = True
        lhs_plot_layout = QVBoxLayout(); layout.addLayout(lhs_plot_layout)
        self.data_plot = LineCanvas(self); lhs_plot_layout.addWidget(self.data_plot)
        self.corrected_plot = LineCanvas(self); lhs_plot_layout.addWidget(self.corrected_plot)
        lhs_checkbox = QCheckBox(text="Plot All"); lhs_checkbox.setChecked(False)
        lhs_plot_layout.addWidget(lhs_checkbox)
        lhs_checkbox.checkStateChanged.connect(partial(self.on_checkbox_change, lhs_checkbox,
                                                        "_lhs_median"))

        self._rhs_median = False
        rhs_plot_layout = QHBoxLayout(); layout.addLayout(rhs_plot_layout)
        self.diff_plot = BaseCanvas(self); rhs_plot_layout.addWidget(self.diff_plot)
        self.outlier_plot = LineCanvas(self); rhs_plot_layout.addWidget(self.outlier_plot)
        rhs_checkbox = QCheckBox(text="Plot Median"); rhs_checkbox.setChecked(True)
        rhs_plot_layout.addWidget(rhs_checkbox)
        rhs_checkbox.checkStateChanged.connect(partial(self.on_checkbox_change, rhs_checkbox, 
                                                       "_rhs_median"))
        

    def update_data(self, ydata:np.ndarray, result:ProcessingResult):
        # from processing results get all the data I want!
        # this will be xdata, ydata (data), corrected, outliers, vals, mad (metadata), scaling (parameters)

        self.ydata = ydata
        self.result = result
        self.plot_lhs_data()
        self.plot_rhs_data()


    def on_checkbox_change(self, checkbox:QCheckBox, median:str, state:Qt.CheckState):
        if state == Qt.CheckState.Checked:
            checkbox.setText("Plot Median")
            setattr(self, median, False)
            median = False
        else:
            checkbox.setText("Plot All")
            setattr(self, median, True)
            
        self.plot_lhs_data()
        self.plot_rhs_data()

    def plot_lhs_data(self):
        if self.result is not None:
            corrected = self.result["data"]["ydata"]
            ydata = self.ydata
            xdata = self.result["data"]["xdata"]
            if self._lhs_median is True:
                xy = "single"
                corrected = np.median(corrected, axis=0)
                ydata = np.median(ydata, axis=0)
                
            else: xy = "stack"

            self.data_plot.plot_data(xdata, ydata, xy_mode=xy)
            self.corrected_plot.plot_data(xdata, corrected, xy_mode=xy)


    def plot_rhs_data(self):
        if self.result is not None:

            outs = self.result["meta"]["out_scans"]
            xdata = self.result["data"]["xdata"]
            vals = self.result["meta"]["ssq"]
            mad = self.result["meta"]["mad"]
            scaling = self.result["info"]["parameters"]["scaling"]


            if self._rhs_median is True:
                xy = "single"
                outs = np.median(outs, axis=0)
            else:
                xy = "stack"

            self.outlier_plot.plot_data(xdata, outs, xy)

            self.diff_plot.ax.plot(vals)
            self.diff_plot.ax.axhspan(0, mad*scaling, alpha=0.4)
            self.diff_plot.ax.set_ylabel("SSQ Difference"); self.diff_plot.ax.set_xlabel("Scan Index")
            self.diff_plot.draw_idle()