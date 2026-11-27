# combo to select the main dataset to run further analysis on.
# will default to the most recent entry in "proc_data".

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QComboBox)
from xas_ui.model.model import ExpData, FullDataModel, ProcData
from xas_ui.model.signal_utils import WorkerSignals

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
        self.button = QPushButton("Set"); combo_layout.addWidget(self.button)
        self.button.setDisabled(True)
        self.button.clicked.connect(self.on_change_dataset)


    def update_view(self, data:dict[str, ProcData]|None):
        self.dataset_combo.clear()
        self.dataset_combo.addItem("Raw Data")
        if data is None: return

        self.button.setDisabled(False)
        for k in data.keys():
            self.dataset_combo.addItem(k)

    def on_change_dataset(self):
        # open a window to select main x, y data if necessary?
        # send a signal to get data information to put into the window.
        print("changing dataset to ", self.dataset_combo.currentText())
        self.signals.result.emit(self.dataset_combo.currentText())