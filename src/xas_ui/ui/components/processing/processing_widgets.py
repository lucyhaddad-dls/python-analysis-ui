
from PySide6.QtWidgets import (QHBoxLayout, QVBoxLayout, QComboBox, QLabel,
                               QPushButton, QListWidget, QWidget)

from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData, ProcessingResult

class ProcessingWidgets(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)
        title = QLabel("<h4>Processing Options<h4/>")
        layout.addWidget(title)


        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Crop Data</h5>")
        crop_button = QPushButton("Run")
        crop_button.setDisabled(True)
        [tmp_layout.addWidget(w) for w in [label, crop_button]]
        layout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Outlier Rejection</h5>")
        outlier_button = QPushButton("Run")
        outlier_button.setDisabled(True)
        [tmp_layout.addWidget(w) for w in [label, outlier_button]]
        layout.addLayout(tmp_layout)


        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Pre Edge Background</h5>")
        pre_button = QPushButton("Run")
        pre_button.setDisabled(True)
        [tmp_layout.addWidget(w) for w in [label, pre_button]]
        layout.addLayout(tmp_layout)

        self.buttons = {"crop": crop_button,
                        "outlier": outlier_button,
                        "pre_edge": pre_button}

    def enable_buttons(self, data:ExpData|ProcData=None):
        ...
        # for k, v in self.buttons.items():
            # v.setDisabled(False)
            # set data for relevant widgets?