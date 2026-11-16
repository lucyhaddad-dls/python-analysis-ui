from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QFileDialog)
from pathlib import Path, PosixPath
from .reference_analysis_component import RefAnalysisWidget
from .stack_data_popup import StackDialog
from python_analysis_ui.utils.data import get_xy_mode

class PreprocessOptions(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QVBoxLayout()
        self.setLayout(layout)

        title = QLabel("Preprocessing Options")
        layout.addWidget(title)

        hlayout = QHBoxLayout()
        label = QLabel("Reference Dataset Analysis")
        # set disabled by default.
        self.ref_button = QPushButton("Run")
        self.ref_button.setDisabled(True)
        self.ref_button.clicked.connect(self.on_ref_analysis)
        [hlayout.addWidget(w) for w in [label, self.ref_button]]
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        label = QLabel("Stack to One Energy Axis")
        self.stack_button = QPushButton("Run")
        self.stack_button.setDisabled(True)
        self.stack_button.clicked.connect(self.on_stack_data)
        [hlayout.addWidget(w) for w in [label, self.stack_button]]
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        label = QLabel("Read in More Data")
        self.read_button = QPushButton("Run")
        # set disbled by default.
        self.read_button.setDisabled(True)
        self.read_button.clicked.connect(self.on_read_data)
        [hlayout.addWidget(w) for w in [label, self.read_button]]
        layout.addLayout(hlayout)



    def on_read_data(self):
        init_path = self.parent.data_holder.data.meta.path
        filenames, _ = QFileDialog.getOpenFileNames(parent=self, caption="Select File(s)",
                                                    dir="/example_data")
        if filenames is None:
            raise RuntimeError("File Dialog did not execute.")
        
        if isinstance(init_path, Path) or isinstance(init_path, PosixPath):
            init_path = str(init_path)
        else:
            init_path = [str(i) for i in init_path]

        if isinstance(filenames, list) and len(filenames) == 1:
                filenames = filenames[0]

        if isinstance(filenames, str):
            if isinstance(init_path, str):
                init_path = [init_path, filenames]
            else:
                init_path.append(filenames)

        if isinstance(filenames, list):
            if isinstance(init_path, str):
               filenames.insert(0, init_path)
               init_path = filenames
            else:
                init_path.extend(filenames)

        self.parent.read_data(init_path)

    def refresh_view(self):
        if hasattr(self.parent.data_holder, "data"):
            self.read_button.setDisabled(False)
            self.stack_button.setDisabled(False)
            if "reference" in [a[0] for a in self.parent.data_holder.available_measurements]:
                self.ref_button.setDisabled(False)
            else:
                self.ref_button.setDisabled(True)
            mode = get_xy_mode(self.parent.data_holder.data.energy,
                              self.parent.data_holder.data.mu)
            if mode == "stack":
                self.stack_button.setDisabled(True)
        else:
            self.read_button.setDisabled(True)
            self.stack_button.setDisabled(True)

    def on_ref_analysis(self):
        self.window = RefAnalysisWidget(self.parent.data_holder, self,)
        self.window.show()

    def on_stack_data(self):
        self.window = StackDialog(self.parent.data_holder, self)
        self.window.show()

    def update_view(self):
        self.parent.update_mode()