from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDoubleSpinBox)
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.model.signal_utils import WorkerSignals


class OutlierScansDialog(QWidget):
    def __init__(self, data:ExpData|ProcData, 
                 parent=None):
        super().__init__()
        # self.setGeometry(500, 100, 600, 600)
        self.setGeometry(2500, 100, 600, 600)
        self.signals = WorkerSignals()
        self.data = data

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h5>Outlier Scans</h5>"))

        tmp_layout = QHBoxLayout()
        tmp_layout.addWidget(QLabel("<small>Scaling:</small>"))
        self.scaling_box = QDoubleSpinBox(decimals=0.5,
                                          maximum=100,
                                          minimum=0,
                                          value=3)
        tmp_layout.addWidget(self.scaling_box)
        layout.addLayout(tmp_layout)


