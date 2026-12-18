from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                               QPushButton,)

from xas_ui.model.data_model import ExpData, ProcData
from xas_ui.misc.signal_utils import WorkerSignals

class CorrectionsList(QWidget):
    def __init__(self, 
                 proc_data_signal: WorkerSignals,
                 parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h4>Corrections Options</h4>"))

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Outlier Detection"))
        self.outlier_button = QPushButton("Run")
        self.outlier_button.setDisabled(True)
        hlayout.addWidget(self.outlier_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Pre Edge Background"))
        self.pre_edge_button = QPushButton("Run")
        self.pre_edge_button.setDisabled(True)
        hlayout.addWidget(self.pre_edge_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Post Edge Background"))
        self.post_edge_button = QPushButton("Run")
        self.post_edge_button.setDisabled(True)
        hlayout.addWidget(self.post_edge_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Denoising/Averaging"))
        self.denoise_button = QPushButton("Run")
        self.denoise_button.setDisabled(True)
        hlayout.addWidget(self.denoise_button)
        layout.addLayout(hlayout)

    def update_view(self, data:ExpData|ProcData):
        for button in [self.outlier_button, self.pre_edge_button,
                       self.post_edge_button, self.denoise_button]:
            button.setDisabled(False)
