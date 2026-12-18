from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout)

import numpy as np

from .line_plot import LinePlot
from .base_canvas import BaseCanvas
from .plot_controller import PlotController

class ReferenceAnalalysisPlot(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        self.line_plot = LinePlot()
        self.e0_plot = BaseCanvas()
        [layout.addWidget(w) for w in [self.line_plot, self.e0_plot]]

    def plot_data(self, data:PlotController):
        self.line_plot.plot_data(data)

    def plot_e0_data(self, data:PlotController, e0_pred,
                     e0_calc, Eshifts):
        self.e0_plot.ax.clear()

        if data.xy_mode == "single":
            _idxe = int(np.abs(data.x - e0_calc).argmin())
            _idxp = int(np.abs(data.x-e0_pred).argmin())

            minE = np.min([e0_calc, e0_pred])
            maxE = np.max([e0_calc, e0_pred])

            lo = int(np.abs(data.x - (minE - 100)).argmin())
            hi = int(np.abs(data.x - (maxE + 100)).argmin())

            self.line_plot.ax.plot(data.x[_idxe], data.y[_idxe], "rx",
                              label = r"$e0_{calc}$")
           
            self.line_plot.ax.plot(data.x[_idxp], data.y[_idxp], "bx",
                              label=r"$e0_{pred}$")
    
            self.e0_plot.ax.plot(data.x[lo:hi], data.y[lo:hi])
            self.e0_plot.ax.plot(data.x[_idxe], data.y[_idxe], "rx",
                                          label = r"$e0_{calc}$")
            self.e0_plot.ax.plot(data.x[_idxp], data.y[_idxp], "bx",
                                          label=r"$e0_{pred}$")

            self.e0_plot.ax.annotate(f"$\Delta E_0 = {round(Eshifts, 5)} eV$",
                            xytext=(np.mean(data.x[lo:hi]), np.mean(data.y[lo:hi])), 
                            xy = (np.mean(data.x[lo:hi]), np.mean(data.y[lo:hi])))

        if data.xy_mode == "stack":
            _idxe = int(np.abs(data.x - e0_calc).argmin())
            _idxp = int(np.abs(data.x-e0_pred).argmin())

            self.line_plot.ax.plot(data.x[_idxe], data.y[:,_idxe].T, "rx",
                                          label = r"$e0_{calc}$")
            self.line_plot.ax.plot(data.x[_idxp], data.y[:,_idxp].T, "bx",
                                          label=r"$e0_{pred}$")

            self.e0_plot.ax.clear()
            self.e0_plot.ax.set_title(r"$\Delta E_0$")
            self.e0_plot.ax.plot(Eshifts, "o-")
            self.e0_plot.ax.set_xlabel("Scan Index")
            self.e0_plot.ax.set_ylabel(r"$E0_{pred} - E0_{calc} (eV)")

        if data.xy_mode == "multi":
            for i in range(len(e0_calc)):
                _idxe = int(np.abs(data.x[i,:] - e0_calc[i]).argmin())
                _idxp = int(np.abs(data.x[i,:] - e0_pred[i]).argmin())

                line1 = self.line_plot.ax.plot(data.x[i,_idxe], data.y[i, _idxe], "rx")
                line2 = self.line_plot.ax.plot(data.x[i,_idxp], data.y[i, _idxp], "bx")
                self.e0_plot.ax.set_title(r"$\Delta E_0$")
                self.e0_plot.ax.plot(Eshifts, "o-")
                self.e0_plot.ax.set_xlabel("Scan Index")
                self.e0_plot.ax.set_ylabel(r"$E0_{pred} - E0_{calc} (eV)$")

            line1[0].set_label(r"$e0_{calc}$")
            line2[0].set_label(r"$e0_{pred}$")

        self.line_plot.ax.legend()
        self.e0_plot.draw_idle()
        self.line_plot.draw_idle()