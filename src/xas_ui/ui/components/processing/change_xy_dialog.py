from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDialog, QCheckBox)
from PySide6.QtCore import Qt
from xas_ui.ui.plotting.stacked_data_plot import StackedDataPlot
from xas_ui.model.model import ProcData, ProcessingResult
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.data_utils import get_xy_mode
from typing import Literal
from functools import partial
import numpy as np

class XYChecklist(QWidget):
    def __init__(self, xy:list[str], 
                initial:str,
                axis:Literal["x", "y"],
                parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)
        if axis == "x":
            layout.addWidget(QLabel("X Axis"))
        else:
            layout.addWidget(QLabel("Y Axis"))

        self.checkboxes = []

        for i in range(len(xy)):
            value = xy[i]
            check = QCheckBox(f"{value}")
            if value == initial:
                check.setChecked(True)
      
            self.checkboxes.append(check)
            layout.addWidget(check)
            check.checkStateChanged.connect(partial(self.on_checkbox_change, axis, i))

    def on_checkbox_change(self, axis:Literal["x", "y"], indx:int, val):

        if val == Qt.CheckState.Unchecked:
            self.signals.result.emit((axis, None))
    
        checkbox = self.checkboxes[indx]
        label = checkbox.text()
        for i in range(len(self.checkboxes)):
            if i != indx:
                self.checkboxes[i].setChecked(False)
        self.signals.result.emit((axis, label))


class ChangeXYDialog(QDialog):
    def __init__(self, data:ProcData, parent=None):
        super().__init__()
        self.setGeometry(300, 500, 500, 500)
        self.setWindowTitle("Change X/Y")
        self.signals = WorkerSignals()
        self.data = data

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h3>Change X/Y</h3>"))

        self.xlabel = self.data.xlabel
        self.ylabel = self.data.ylabel
        self.xdata = data.xdata
        self.ydata = data.ydata

        xy_list = self.data.get_xy_options()

        tmp_layout = QVBoxLayout(); layout.addLayout(tmp_layout)
        checkbox_layout = QHBoxLayout()
        tmp_layout.addLayout(checkbox_layout)
       

        x_options = XYChecklist(xy_list, self.data.xlabel, "x")
        y_options = XYChecklist(xy_list, self.data.ylabel, "y")
        [checkbox_layout.addWidget(w) for w in [x_options, y_options]]

        self.button = QPushButton("Accept")
        tmp_layout.addWidget(self.button)
        self.button.clicked.connect(self.on_accept)

        x_options.signals.result.connect(self.on_xy_change)
        y_options.signals.result.connect(self.on_xy_change)

        self.plot = StackedDataPlot(self)
        layout.addWidget(self.plot)

        self.plot.plot_raw_data(self.data)

    def get_data_value(self, label:str):
        if label == self.data.xlabel:
            return self.data.xdata
        if label == self.data.ylabel:
            return self.data.ydata
        if label in self.data.metadata.keys():
            return self.data.metadata[label]
        
    def on_xy_change(self, label:tuple[str, str]):

        if label[0] == "x":
            self.xlabel = label[-1]
            if label is not None:                
                self.xdata = self.get_data_value(self.xlabel)
            else:
                self.xdata = np.linspace(0, len(self.ydata -1), len(self.ydata))
        if label[0] == "y":
            self.ylabel = label[-1]
            if label is not None:
                self.ydata = self.get_data_value(self.ylabel)
            else:
                self.ydata = None
        try:
            mode = get_xy_mode(self.xdata, self.ydata)
            self.plot.plot_data(self.xdata, self.ydata, mode)
            self.button.setDisabled(False)
        except:
            [plot.clear_plot() for plot in self.plot.plots]
            self.button.setDisabled(True)
            

    def on_accept(self):
        res: ProcessingResult = {
            "data": {"xdata":self.xdata, "ydata":self.ydata},
            "meta": self.data.metadata,
            "info": {"name": "change xy", 
                     "parameters":{"xlabel_old": self.data.xlabel, "xlabel": self.xlabel,
                                "ylabel_old": self.data.ylabel, "ylabel": self.ylabel}
                    },
            "name": self.data.name,
            "overwrite": True
        }
        self.signals.result.emit(res)
        self.signals.finished.emit()
        self.accept()

# need to rewrite this with new xy stuff.