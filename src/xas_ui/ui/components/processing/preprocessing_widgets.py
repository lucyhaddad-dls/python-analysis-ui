from PySide6.QtWidgets import (QHBoxLayout, QVBoxLayout, QComboBox, QLabel,
                               QPushButton, QListWidget, QWidget)

from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcessingResult, ProcData
from .ref_analysis_widget import RefAnalysisWidget
from .stack_data_dialog import StackDataDialog
from ..save_data_dialog import SaveDataDialog
from .crop_data_widget import CropDataWidget
from functools import partial
from typing import Literal

class PreprocessingWidgets(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)
        title = QLabel("<h4>Preprocessing Options<h4/>")
        layout.addWidget(title)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Reference Dataset Analysis</h5>")
        #setting disabled by default:
        ref_button = QPushButton("Run")
        ref_button.setDisabled(True)
        ref_button.clicked.connect(self.on_ref_analysis)
        [tmp_layout.addWidget(w) for w in [label, ref_button]]
        layout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Stack to Single Axis</h5>")
        stack_button = QPushButton("Run")
        stack_button.setDisabled(True)
        stack_button.clicked.connect(self.on_stack_data)
        [tmp_layout.addWidget(w) for w in [label, stack_button]]
        layout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h5>Crop Data</h5>")
        self.crop_widget = CropDataWidget(self)
        [tmp_layout.addWidget(w) for w in [label, self.crop_widget]]
        layout.addLayout(tmp_layout)


        self.buttons = {"ref":ref_button, 
                        "stack": stack_button,}

    # should update this to use same format as the processing/diagnostics widgets.

    def enable_buttons(self, data:ExpData|ProcData):
        self.data = data
        self.crop_widget.update_data(data)

        if data.xy_mode == "multi":
            self.buttons["stack"].setDisabled(False)
        else:
            self.buttons["stack"].setDisabled(True)
        if isinstance(data, ExpData):
            if hasattr(data.data.refData, "murefer") and data.data.refData.murefer is not None:
                self.buttons["ref"].setDisabled(False)
        else:
            self.buttons["ref"].setDisabled(True)

    def on_ref_analysis(self):
        self.ref_widget = RefAnalysisWidget(self)
        self.ref_widget.update_data(self.data)
        self.ref_widget.show()
        self.ref_widget.signals.finished.connect(partial(self.save_data, "shift data"))

    def on_stack_data(self):
        self.stack_dialog = StackDataDialog(self)
        self.stack_dialog.show()
        self.stack_dialog.accepted.connect(partial(self.save_data, "stack data"))

    def save_data(self, method:Literal["stack data", "shift data", "crop"],
                  result:ProcessingResult|None=None):
        self.dialog = SaveDataDialog()
        self.dialog.show()
        self.dialog.signals.result.connect(partial(self.write_processed_data, 
                                                   method, result))
        

    def write_processed_data(self, method:Literal["stack data", "shift data", "crop"],
                             result:ProcessingResult|None,
                             save_params:dict[str, str| bool]):

        if method == "stack data":
            res: ProcessingResult = {"data": {"xdata":None, "ydata":None},
                                 "info": {"name": "stack data",
                                          "parameters":{}},
                                          "name": save_params["name"],
                                          "meta": {},
                                    "overwrite":save_params["overwrite"]}

        if method == "shift data":
            res: ProcessingResult = self.ref_widget.res
            res["name"] = save_params["name"]
            res["overwrite"] = save_params["overwrite"]

        if method == "crop":
            res = result
            res["name"] = save_params["name"]
            res["overwrite"] = save_params["overwrite"]

        self.signals.result.emit(res)
        self.signals.finished.emit()

