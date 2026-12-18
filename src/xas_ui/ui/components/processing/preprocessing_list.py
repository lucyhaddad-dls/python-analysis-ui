from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QFileDialog)

from xas_ui.model.data_model import ExpData, ProcData, ProcessingResult
from xas_ui.model.data_utils import check_aq_mode
from xas_ui.misc.signal_utils import WorkerSignals
from xas_ui.ui.components.file_dialog import FileDialogWidget
from xas_ui.ui.components.plotting.crop_plot import CropDataPlot
from .reference_analysis_widget import RefAnalysisWidget


class PreprocessingList(QWidget):
    def __init__(self,
                 proc_data_signal: WorkerSignals,
                 file_open_signal: WorkerSignals,
                parent=None):
        super().__init__()

        self.processed_data_signals = proc_data_signal
        self._current_paths = []

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("Preprocessing Options"))

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Crop Data"))
        self.crop_button = QPushButton("Crop")
        hlayout.addWidget(self.crop_button)
        self.crop_button.setDisabled(True)
        self.crop_widget = CropDataPlot()
        self.crop_button.clicked.connect(self.on_crop_data)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Reference Dataset Analysis"))
        self.ref_widget = RefAnalysisWidget()

        self.ref_button = QPushButton("Run")
        self.ref_button.setDisabled(True)
        self.ref_button.clicked.connect(self.on_ref_analysis)
        hlayout.addWidget(self.ref_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Stack to One Energy Axis"))
        self.stack_button = QPushButton("Run")
        # self.stack_widget = StackDataDialog()
        self.stack_button.setDisabled(True)
        # self.stack_button.clicked.connect(self.on_stack_data)
        hlayout.addWidget(self.stack_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Read in More Data"))
        self.read_data_button = FileDialogWidget(signal = file_open_signal)
        self.read_data_button.button.setDisabled(True)
        hlayout.addWidget(self.read_data_button)
        layout.addLayout(hlayout)

    def update_view(self, data:ExpData|ProcData):
        self.read_data_button.button.setDisabled(False)
        self.crop_button.setDisabled(False)
        self.crop_widget.set_data(data)
        self.ref_widget.set_data(data)

        self.stack_button.setDisabled(False)
        self.ref_button.setDisabled(True)

        if isinstance(data, ExpData):
            props = check_aq_mode(data.data)
            if "reference" in props:
                self.ref_button.setDisabled(False)

        if data.xy_mode == "stack" or data.xy_mode == "single":
            self.stack_button.setDisabled(True)
        else:
            self.stack_button.setDisabled(False)
            self.read_data_button.setDisabled(False)

        if isinstance(data, ProcData):
            paths = data.metadata["path"]
        else:
            paths = data.data.meta.path

        if isinstance(paths, list): paths = [str(p) for p in paths]
        else: paths = str(paths)

        self.read_data_button._inital_paths = paths

    def on_crop_data(self):

        self.crop_widget.plot_data()
        self.crop_widget.show()
        self.crop_widget.signals.result.connect(self.on_data_processed)

    def on_ref_analysis(self):
        self.ref_widget.show()
        # self.ref_widget.signals.result.connect(self.on_data_processed)
        
    # def on_stack_data(self):
    #     self.stack_widget.show()

    def on_data_processed(self, result:ProcessingResult):
        self.processed_data_signals.result.emit(result)