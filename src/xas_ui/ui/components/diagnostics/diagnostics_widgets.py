
from PySide6.QtWidgets import (QHBoxLayout, QVBoxLayout, QComboBox, QLabel,
                               QPushButton, QListWidget, QWidget)

from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from ..save_data_dialog import SaveDataDialog
from .outliers_widget import OutliersWidget
from functools import partial

class DiagnosticsWidgets(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h4>Diagnostics & Corrections</h4>"))

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<h5>Outliers</h5>")
        outlier_widget = OutliersWidget(self)
        [tmp_layout.addWidget(w) for w in [label,outlier_widget]]

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<h5>Signal:Noise Estimation</h5>")
        [tmp_layout.addWidget(w) for w in [label,]]
        
        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<h5>PCA</h5>")
        [tmp_layout.addWidget(w) for w in [label,]]

        tmp_layout = QHBoxLayout(); layout.addLayout(tmp_layout)
        label = QLabel("<h5>SNIP Correction</h5>")
        [tmp_layout.addWidget(w) for w in [label,]]

        self.widgets = [outlier_widget,]

    def enable_buttons(self, data:ExpData|ProcData=None):
        if data is not None:
            [widget.update_data(data) for widget in self.widgets]

    def save_data(self, result:ProcessingResult):
        self.dialog = SaveDataDialog()
        self.dialog.show()
        self.dialog.signals.result.connect(partial(self.write_processed_data, 
                                                   result))

    def write_processed_data(self, result:ProcessingResult,
                             save_params:dict[str, str|bool]):
        result["name"] = save_params["name"]
        result["overwrite"] = save_params["overwrite"]
        self.signals.result.emit(result)
        self.signals.finished.emit()
        
        
