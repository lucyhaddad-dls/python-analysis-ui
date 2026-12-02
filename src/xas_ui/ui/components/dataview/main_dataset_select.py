# combo to select the main dataset to run further analysis on.
# will default to the most recent entry in "proc_data".

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QComboBox)
from PySide6.QtCore import (QObject, Signal)
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from .set_axis_dialog import SetAxisDialog
from functools import partial
from xas_ui.misc.signal_utils import WorkerSignals

class MainDatasetSelect(QWidget):
    def __init__(self,
                 main_data_signal:WorkerSignals,
                 proc_data_signal:WorkerSignals,
                 parent=None):
        super().__init__()

        self.setMaximumHeight(100)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h4>Change Main Dataset</h4>"))

        combo_layout = QHBoxLayout(); layout.addLayout(combo_layout)
        self.dataset_combo = QComboBox(); combo_layout.addWidget(self.dataset_combo)
 
        button_layout = QHBoxLayout(); combo_layout.addLayout(button_layout)
        self.button = QPushButton("Set"); button_layout.addWidget(self.button)
        self.button.setDisabled(True)
        self.button.clicked.connect(partial(self.on_change_dataset, main_data_signal))

        self.xy_button = QPushButton("Change x/y"); button_layout.addWidget(self.xy_button)
        self.xy_button.setDisabled(True)
        self.xy_button.clicked.connect(partial(self.on_change_xy, proc_data_signal))

    def update_view(self, data:dict[str, ProcData]|ExpData|None):
        self.dataset_combo.clear()
        if isinstance(data, dict) and "Raw Data" not in data.keys():
            self.dataset_combo.addItem("Raw Data")
        else:
            if isinstance(data, ExpData):
                self.dataset_combo.addItem("Raw Data")
        if data is None:
            self.button.setDisabled(True)
            return

        self.button.setDisabled(False)
        self.xy_button.setDisabled(False)

        if isinstance(data, dict):
            for k in data.keys():
                self.dataset_combo.addItem(k)
            idx = len(data.keys())
            self.dataset_combo.setCurrentIndex(idx)
        # self.on_change_dataset()
        self.set_xy_data(data)

    def on_change_dataset(self, signal:Signal):
        signal.result.emit(self.dataset_combo.currentText())
        signal.finished.emit()

    def set_xy_data(self, data:ExpData|ProcData):
        self.data = data

    def on_change_xy(self, signal:Signal):
        self.win = SetAxisDialog(data=self.data, parent=self)
        self.win.show()

        self.win.signals.result.connect(partial(self.xy_changed, signal))

    def xy_changed(self, signal:Signal, res:ProcessingResult):
        signal.result.emit(res)
        signal.finished.emit()
