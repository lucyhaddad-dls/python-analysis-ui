from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel)
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.model.signal_utils import WorkerSignals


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
        tmp_layout.addWidget(self.metric_combo)
    
