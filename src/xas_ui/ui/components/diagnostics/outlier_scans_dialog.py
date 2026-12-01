from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDoubleSpinBox)
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.model.signal_utils import WorkerSignals
from typing import Literal
from functools import partial
from .outlier_scan_plot import OutlierScansPlot

from xas_ui.model.__xas_toolbox import detect_outlier_scans, remove_outlier_scans

class OutlierScansDialog(QWidget):
    def __init__(self, data:ExpData|ProcData, 
                 parent=None):
        super().__init__()
        # self.setGeometry(500, 100, 600, 600)
        self.setGeometry(2500, 100, 800, 600)
        self.signals = WorkerSignals()
        self.data = data
        self.params ={"y":data.ydata.T, "scaling": 3}

        self.setWindowTitle("Outlier Scans")
        layout = QVBoxLayout(); self.setLayout(layout)
        header = QHBoxLayout(); header.addWidget(QLabel("<h5>Outlier Scans</h5>"))

        label = QLabel("<small>Scaling:</small>"); label.setMaximumWidth(70)
        scaling_box = QDoubleSpinBox(decimals=0.5,
                                          maximum=100,
                                          minimum=0,
                                          value=3)
        scaling_box.setMaximumWidth(100)
        scaling_box.valueChanged.connect(partial(self.on_param_change, "scaling"))
        run_button = QPushButton("Run"); run_button.setMaximumWidth(70)
        [header.addWidget(w) for w in [label, scaling_box, run_button]]
        layout.addLayout(header)

        self.plot = OutlierScansPlot(self)
        layout.addWidget(self.plot)
        run_button.clicked.connect(self.on_button_press)


    def on_param_change(self, param_name:Literal["scaling"], 
                        value:int|float):
        self.params[param_name] = value

    def on_button_press(self):
        ssq, out_pos, mad = detect_outlier_scans(**self.params)
        corrected, outscans = remove_outlier_scans(self.params["y"].T, out_pos)

        result:ProcessingResult = {
            "data": {"xdata": self.data.xdata, "ydata":corrected},
            "meta": {"mad": mad, "out_pos": out_pos, "out_scans":outscans,
                     "ssq": ssq},
            "info": {"name": "remove outlier scans", "parameters":{"scaling":
                                                                   self.params["scaling"]}
                                                                   },
            "name": None,
            "overwrite": True
        }
        self.plot.update_data(self.data.ydata, result)
        # send this result to the plot !
