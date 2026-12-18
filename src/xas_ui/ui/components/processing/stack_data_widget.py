from PySide6.QtWidgets import (QWidget, QDialog, QDialogButtonBox, 
                               QVBoxLayout, QLabel)
from xas_ui.misc.signal_utils import WorkerSignals
from xas_ui.model.data_model import ProcessingParameters
from functools import partial

class StackDataDialog(QDialog):
    def __init__(self,
                proc_data_signal:WorkerSignals,
                parent=None):
        super().__init__()
        self.setGeometry(300, 500, 100, 50)
        self.setWindowTitle("Stack Data")

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(partial(self._accept, proc_data_signal))
        button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Stack Scans to Single X-Axis"))
        layout.addWidget(button_box)
        self.setLayout(layout)

    def _accept(self, signal:WorkerSignals):
        params: ProcessingParameters = {"fn_name":"stack data", 
                                        "name": "",
                                        "params":{}}
        signal.result.emit(params)
        self.accept()