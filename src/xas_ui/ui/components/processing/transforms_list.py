from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                               QPushButton,)

from xas_ui.model.data_model import ExpData, ProcData
from xas_ui.misc.signal_utils import WorkerSignals

class TransformsList(QWidget):
    def __init__(self, 
                 proc_data_signal: WorkerSignals,
                 parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h4>Data Transform Options</h4>"))

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("PCA"))
        self.pca_button = QPushButton("Run")
        hlayout.addWidget(self.pca_button)
        self.pca_button.setDisabled(True)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("k-space/FT"))
        self.ft_button = QPushButton("Run")
        self.ft_button.setDisabled(True)
        hlayout.addWidget(self.ft_button)
        layout.addLayout(hlayout)

    def update_view(self, data:ExpData|ProcData):
        for button in [self.pca_button, self.ft_button]:
            button.setDisabled(False)
