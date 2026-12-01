
from PySide6.QtWidgets import (QHBoxLayout, QVBoxLayout, QLabel,
                               QWidget)

from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from functools import partial
from ..save_data_dialog import SaveDataDialog
from .pre_edge_widget import PreEdgeWidget

class ProcessingWidgets(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)
        title = QLabel("<h4>Processing Options<h4/>")
        layout.addWidget(title)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Pre Edge Background</h5>")
        self.pre_edge_widget = PreEdgeWidget(self)
        [tmp_layout.addWidget(w) for w in [label, self.pre_edge_widget]]
        layout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5><Post Edge Background/h5>")
        [tmp_layout.addWidget(w) for w in [label,]]
        layout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>K-space / Fourier / Wavelet Transform</h5>")
        [tmp_layout.addWidget(w) for w in [label,]]
        layout.addLayout(tmp_layout)


    def enable_buttons(self, data:ExpData|ProcData=None):
        self.pre_edge_widget.update_data(data)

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