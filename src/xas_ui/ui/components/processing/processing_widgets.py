
from PySide6.QtWidgets import (QHBoxLayout, QVBoxLayout, QComboBox, QLabel,
                               QPushButton, QListWidget, QWidget)

from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from functools import partial
from ..save_data_dialog import SaveDataDialog
from .crop_data_widget import CropDataWidget
from .pre_edge_widget import PreEdgeWidget

class ProcessingWidgets(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)
        title = QLabel("<h4>Processing Options<h4/>")
        layout.addWidget(title)


        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Crop Data</h5>")
        self.crop_widget = CropDataWidget(self)
        [tmp_layout.addWidget(w) for w in [label, self.crop_widget]]
        layout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Outlier Rejection</h5>")
        outlier_button = QPushButton("Run")
        outlier_button.setDisabled(True)
        [tmp_layout.addWidget(w) for w in [label, outlier_button]]
        layout.addLayout(tmp_layout)


        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Pre Edge Background</h5>")
        self.pre_edge_widget = PreEdgeWidget(self)
        [tmp_layout.addWidget(w) for w in [label, self.pre_edge_widget]]
        layout.addLayout(tmp_layout)

        self.buttons = {
                        "outlier": outlier_button,}

    def enable_buttons(self, data:ExpData|ProcData=None):
        self.crop_widget.update_data(data)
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