from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                               QPushButton,)

from xas_ui.model.data_model import ExpData, ProcData
from xas_ui.misc.signal_utils import WorkerSignals

class FittingList(QWidget):
    def __init__(self, 
                 proc_data_signal: WorkerSignals,
                 parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h4>Corrections Options</h4>"))

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Set Fitting Datasets"))
        self.dataset_button = QPushButton("Set")
        self.dataset_button.setDisabled(True)
        hlayout.addWidget(self.dataset_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("MCR-ALS"))
        self.mcr_button = QPushButton("Run")
        self.mcr_button.setDisabled(True)
        hlayout.addWidget(self.mcr_button)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("LCF"))
        self.lcf_button = QPushButton("Run")
        self.lcf_button.setDisabled(True)
        hlayout.addWidget(self.lcf_button)
        layout.addLayout(hlayout)


    def update_view(self, data:ExpData|ProcData):
        for button in [self.dataset_button, self.mcr_button,
                       self.lcf_button]:
            button.setDisabled(False)