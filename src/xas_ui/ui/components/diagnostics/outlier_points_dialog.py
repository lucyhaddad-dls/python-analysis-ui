from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDoubleSpinBox, QStackedWidget)
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.model.signal_utils import WorkerSignals
from typing import Literal
from functools import partial

# gesd params = [filter size (int), p (float), max outs (int)]
# mad params = stdev params = [filter size (int), order (int), tol (float)]

class GesdParams(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        self.params = {"filter_size": 200, 
                       "p": 0.05,
                       "no_outs": 50}

        layout = QVBoxLayout(); self.setLayout(layout)

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<small>Filter Size:</small>")
        widget = QDoubleSpinBox(singleStep=10, decimals=0)
        widget.setRange(10, 1000); widget.setValue(200)
        widget.valueChanged.connect(partial(self.on_param_change, "filter_size"))
        [tmp_layout.addWidget(w) for w in [label, widget]]

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<small>p-value:</small>")
        widget = QDoubleSpinBox(value=0.05, minimum=0, maximum=1, singleStep=0.01)
        widget.valueChanged.connect(partial(self.on_param_change, "p"))
        [tmp_layout.addWidget(w) for w in [label, widget]]

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<small>Maximum No. Outliers:</small>")
        widget = QDoubleSpinBox(minimum=0, maximum=1000, singleStep=1,
                                decimals=0)
        widget.setValue(50)
        widget.valueChanged.connect(partial(self.on_param_change, "no_outs"))
        [tmp_layout.addWidget(w) for w in [label, widget]]


    def on_param_change(self, param_name:Literal["filter_size", "p", "no_outs"], 
                        value:int|float):
        self.params[param_name] = value

class StdevParams(QWidget):
    def __init__(self, method:Literal["stdev", "MAD"]="stdev",
                  parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        self.params = {"filter_size": 200, 
                       "order": 3,
                       "tol": 3,
                       "method": method}

        layout = QVBoxLayout(); self.setLayout(layout)

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<small>Filter Size:</small>")
        widget = QDoubleSpinBox(singleStep=10, decimals=0)
        widget.setRange(10, 1000); widget.setValue(200)
        widget.valueChanged.connect(partial(self.on_param_change, "filter_size"))
        [tmp_layout.addWidget(w) for w in [label, widget]]

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<small>Poly. Order:</small>")
        widget = QDoubleSpinBox(value=3, minimum=0, maximum=10, singleStep=1, 
                                decimals=0)
        widget.valueChanged.connect(partial(self.on_param_change, "order"))
        [tmp_layout.addWidget(w) for w in [label, widget]]

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<small>Tolerance:</small>")
        widget = QDoubleSpinBox(value=3, minimum=0, maximum=10, singleStep=0.1)
        widget.valueChanged.connect(partial(self.on_param_change, "tol"))
        [tmp_layout.addWidget(w) for w in [label, widget]]

    def on_param_change(self, param_name:Literal["filter_size", "order", "tol"], 
                        value:int|float):
        self.params[param_name] = value


class OutlierPointsDialog(QWidget):
    def __init__(self, data:ExpData|ProcData, 
                 parent=None):
        super().__init__()
        # self.setGeometry(500, 100, 600, 600)
        self.setGeometry(2500, 100, 600, 600)
        self.signals = WorkerSignals()
        self.data = data

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h5>Outlier Points</h5>"))

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        tmp_layout.addWidget(QLabel("<small>Metric:</small>"))
        metrics = ["GESD", "STDEV", "MAD"]
        self.metric_combo = QComboBox(); self.metric_combo.addItems(metrics)
        self.metric_combo.setCurrentIndex(0)
        tmp_layout.addWidget(self.metric_combo)

        hlayout = QHBoxLayout(); layout.addLayout(hlayout)

        self.paramview = QStackedWidget(); hlayout.addWidget(self.paramview)
        gesd_params = GesdParams()
        mad_params = StdevParams(method="MAD")
        stdev_params = StdevParams()
        self.param_widgets = [gesd_params, mad_params, stdev_params]
        [self.paramview.addWidget(w) for w in self.param_widgets]
        self.paramview.setCurrentIndex(0)
        self.metric_combo.currentIndexChanged.connect(self.on_metric_change)

        run_button = QPushButton("Run With These Parameters")
        layout.addWidget(run_button)

    def on_metric_change(self):
        index = self.metric_combo.currentIndex()
        self.paramview.setCurrentIndex(index)