# combo to select the main dataset to run further analysis on.
# will default to the most recent entry in "proc_data".

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QComboBox)
from xas_ui.model.model import ExpData, FullDataModel, ProcData
from xas_ui.model.signal_utils import WorkerSignals
from .processing.change_xy_dialog import ChangeXYDialog

class MainDatasetSelect(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.signals = WorkerSignals()
        self.setMaximumHeight(100)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h4>Change Main Dataset</h4>"))

        combo_layout = QHBoxLayout(); layout.addLayout(combo_layout)
        self.dataset_combo = QComboBox(); combo_layout.addWidget(self.dataset_combo)
        self.dataset_combo.addItem("Raw Data")

        button_layout = QHBoxLayout(); combo_layout.addLayout(button_layout)
        self.button = QPushButton("Set"); button_layout.addWidget(self.button)
        self.button.setDisabled(True)
        self.button.clicked.connect(self.on_change_dataset)

        self.xy_button = QPushButton("Change x/y"); button_layout.addWidget(self.xy_button)
        self.xy_button.setDisabled(True)
        self.xy_button.clicked.connect(self.on_change_xy)

    def update_view(self, data:dict[str, ProcData]|None):
        self.dataset_combo.clear()
        self.dataset_combo.addItem("Raw Data")
        if data is None:
            self.button.setDisabled(True)
            self.xy_button.setDisabled(True)
            return

        self.button.setDisabled(False)
        self.xy_button.setDisabled(False)
        for k in data.keys():
            self.dataset_combo.addItem(k)

    def on_change_dataset(self):
        self.signals.result.emit(self.dataset_combo.currentText())

    def set_xy_data(self, data:ExpData|ProcData):
        self.data = data

    def on_change_xy(self):
        self.win = ChangeXYDialog(data=self.data, parent=self)
        self.win.show()