from PySide6.QtWidgets import (QHBoxLayout, QVBoxLayout, QComboBox, QLabel,
                               QPushButton, QListWidget, QWidget)
from xas_ui.model.data_model import XYData
from xas_ui.model.signal_utils import WorkerSignals
from .preprocessing.ref_analysis_widget import RefAnalysisWidget

class PreprocessingOptionsViewer(QWidget):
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
        [tmp_layout.addWidget(w) for w in [label, stack_button]]
        layout.addLayout(tmp_layout)

        self.buttons = {"ref":ref_button, 
                        "stack": stack_button,}


    def enable_buttons(self, data:XYData):

        self.data = data

        if data.xy_mode == "multi":
            self.buttons["stack"].setDisabled(False)
        else:
            self.buttons["stack"].setDisabled(True)

        if hasattr(data.data.refData, "murefer") and data.data.refData.murefer is not None:
            self.buttons["ref"].setDisabled(False)
        else:
            self.buttons["ref"].setDisabled(True)

    def on_ref_analysis(self):
        self.ref_widget = RefAnalysisWidget(self)
        self.ref_widget.update_data(self.data)
        self.ref_widget.show()
        self.ref_widget.signals.result.connect(self.write_proc_data)

    def write_proc_data(self, data:dict):
        self.signals.result.emit(data)