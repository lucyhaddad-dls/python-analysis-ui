from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QFileDialog)
from pathlib import Path, PosixPath
from xas_ui.model.data_model import ExpData, ProcData


class PreprocessingList(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        # self.processing_signals = DefaultSignal()
        self._current_paths = []

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("Preprocessing Options"))

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Crop Data"))
        self.crop_button = QPushButton("Crop")
        hlayout.addWidget(self.crop_button)
        self.crop_button.setDisabled(True)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Reference Dataset Analysis"))
        # self.ref_widget = RefAnalysisWidget()

        self.ref_button = QPushButton("Run")
        self.ref_button.setDisabled(True)
        # self.ref_button.clicked.connect(self.on_ref_analysis)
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
        self.read_data_button = QPushButton("Run")
        self.read_data_button.setDisabled(True)
        # self.read_data_button.clicked.connect(self.on_read_data)
        hlayout.addWidget(self.read_data_button)
        layout.addLayout(hlayout)

    def update_view(self, data:ExpData|ProcData):
        self.read_data_button.setDisabled(False)
        self.crop_button.setDisabled(False)
        # self.ref_widget.set_data(data)

        self.stack_button.setDisabled(False)
        self.ref_button.setDisabled(True)

        if isinstance(data, ExpData):
            props = data.get_xy_options()
            if "reference" in props.keys():
                self.ref_button.setDisabled(False)

        if data.xy_mode == "stack" or data.xy_mode == "single":
            self.stack_button.setDisabled(True)
        else:
            self.stack_button.setDisabled(False)
            self.read_data_button.setDisabled(False)

        if isinstance(data, ProcData):
            self._current_paths = data.metadata.path
        else:
            self._current_paths = data.data.meta.path

    # def on_read_data(self):
    #     # file reading comp. could be moved out...
    #     try:
    #         init_path = self._current_paths
    #         filenames, _ = QFileDialog.getOpenFileNames(parent=self, caption="Select File(s)",
    #                                                         dir="/example_data")
    #         if isinstance(init_path, Path) or isinstance(init_path, PosixPath):
    #                     init_path = str(init_path)
    #         else:
    #             init_path = [str(i) for i in init_path]
    
    #         if isinstance(filenames, list) and len(filenames) == 1:
    #                 filenames = filenames[0]

    #         if isinstance(filenames, str):
    #             if isinstance(init_path, str):
    #                 init_path = [init_path, filenames]
    #             else:
    #                 init_path.append(filenames)
    
    #         if isinstance(filenames, list):
    #             if isinstance(init_path, str):
    #                 filenames.insert(0, init_path)
    #                 init_path = filenames
    #             else:
    #                 init_path.extend(filenames)
    #         if init_path is None:
    #             self.io_signals.error.emit(IOError("File Dialog did not execute."))
    #         self.io_signals.result.emit(init_path)
    #     finally:
    #         self.io_signals.finished.emit()

    # def on_ref_analysis(self):
    #     self.ref_widget.show()

    # def on_stack_data(self):
    #     self.stack_widget.show()