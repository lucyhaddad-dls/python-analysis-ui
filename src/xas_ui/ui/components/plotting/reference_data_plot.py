from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget)
import numpy as np
from typing import Literal
from .line_plot import LineCanvas
from .base_canvas import BaseCanvas
from xas_ui.model.data_model import XYData

class ReferenceDataPlot(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QVBoxLayout(); self.setLayout(layout)

        self.line_plot = LineCanvas(self)
        self.e0_plot = BaseCanvas(self)

        layout.addWidget(self.line_plot)
        layout.addWidget(self.e0_plot)

    def plot_data(self, x:np.ndarray|list[np.ndarray], 
                y:np.ndarray|list[np.ndarray],
                xy_mode:Literal["single", "stack", "multi"],):
        
        self.line_plot.plot_data(x, y, xy_mode)

    def plot_e0_data(self, xdata, ydata, xy_mode, e0_pred, e0_calc,
                     Eshifts):

        
        self.e0_plot.ax.clear()

        if xy_mode == "single":
            _idxe = int(np.abs(xdata - e0_calc).argmin())
            _idxp = int(np.abs(xdata-e0_pred).argmin())

            self.line_plot.ax.plot(xdata[_idxe], ydata[_idxe], "rx",
                              label = r"$e0_{calc}$")
           
            self.line_plot.ax.plot(xdata[_idxp], ydata[_idxp], "bx",
                              label=r"$e0_{pred}$")

            minE = np.min([e0_calc, e0_pred])
            maxE = np.max([e0_calc, e0_pred])

            lo = int(np.abs(xdata - (minE - 100)).argmin())
            hi = int(np.abs(xdata - (maxE + 100)).argmin())
    
            self.e0_plot.ax.plot(xdata[lo:hi], ydata[lo:hi])
            self.e0_plot.ax.plot(xdata[_idxe], ydata[_idxe], "rx",
                                          label = r"$e0_{calc}$")
            self.e0_plot.ax.plot(xdata[_idxp], ydata[_idxp], "bx",
                                          label=r"$e0_{pred}$")

            self.e0_plot.ax.annotate(f"$\Delta E_0 = {round(Eshifts, 5)} eV$",
                            xytext=(np.mean(xdata[lo:hi]), np.mean(ydata[lo:hi])), 
                            xy = (np.mean(xdata[lo:hi]), np.mean(ydata[lo:hi])))
           
        if xy_mode == "stack":
            _idxe = int(np.abs(xdata - e0_calc).argmin())
            _idxp = int(np.abs(xdata-e0_pred).argmin())

            self.line_plot.ax.plot(xdata[_idxe], ydata[:,_idxe].T, "rx",
                                          label = r"$e0_{calc}$")
            self.line_plot.ax.plot(xdata[_idxp], ydata[:,_idxp].T, "bx",
                                          label=r"$e0_{pred}$")

            self.e0_plot.ax.clear()
            self.e0_plot.ax.set_title(r"$\Delta E_0$")
            self.e0_plot.ax.plot(Eshifts, "o-")
            self.e0_plot.ax.set_xlabel("Scan Index")
            self.e0_plot.ax.set_ylabel(r"$E0_{pred} - E0_{calc} (eV)")
         
        if xy_mode == "multi":
            for i in range(len(e0_calc)):
                _idxe = int(np.abs(xdata[i,:] - e0_calc[i]).argmin())
                _idxp = int(np.abs(xdata[i,:] - e0_pred[i]).argmin())

                line1 = self.line_plot.ax.plot(xdata[i,_idxe], ydata[i, _idxe], "rx")
                line2 = self.line_plot.ax.plot(xdata[i,_idxp], ydata[i, _idxp], "bx")
                self.e0_plot.ax.set_title(r"$\Delta E_0$")
                self.e0_plot.ax.plot(Eshifts, "o-")
                self.e0_plot.ax.set_xlabel("Scan Index")
                self.e0_plot.ax.set_ylabel(r"$E0_{pred} - E0_{calc} (eV)$")

            line1[0].set_label(r"$e0_{calc}$")
            line2[0].set_label(r"$e0_{pred}$")

        self.line_plot.ax.legend()
        self.e0_plot.draw_idle()
        self.line_plot.draw_idle()
