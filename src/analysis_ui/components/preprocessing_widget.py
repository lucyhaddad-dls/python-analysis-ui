from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QFileDialog)
from pathlib import Path, PosixPath
from xas_toolbox.io import XasMeasurement
from analysis_ui.utils.data_model import check_available_mode, get_xy_mode

class PreprocessingWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("Preprocessing Options"))

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Reference Dataset Analysis"))
        self.ref_button = QPushButton("Run")
        self.ref_button.setDisabled(True)
        self.ref_button.clicked.connect(self.on_ref_analysis)
        hlayout.addWidget(self.ref_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Stack to One Enery Axis"))
        self.stack_button = QPushButton("Run")
        self.stack_button.setDisabled(True)
        self.stack_button.clicked.connect(self.on_stack_data)
        hlayout.addWidget(self.stack_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Read in More Data"))
        self.read_data_button = QPushButton("Run")
        self.read_data_button.setDisabled(True)
        self.read_data_button.clicked.connect(self.on_read_data)
        hlayout.addWidget(self.read_data_button)
        layout.addLayout(hlayout)

    def update_view(self, data:XasMeasurement):
        self.read_data_button.setDisabled(False)
        self.stack_button.setDisabled(False)
        if "reference" in [[a[0]] for a in check_available_mode(data)]:
            self.ref_button.setDisabled(False)
        else: self.ref_button.setDisabled(True)

        mode = get_xy_mode(data.energy, data.mu)

        if mode == "stack":
            self.stack_button.setDisabled(True)
        else:
            self.stack_button.setDisabled(False)
            self.read_data_button.setDisabled(False)

    def on_read_data(self):
        print("read data")

    def on_ref_analysis(self):
        print("ref analysis")

    def on_stack_data(self):
        print("stack data")