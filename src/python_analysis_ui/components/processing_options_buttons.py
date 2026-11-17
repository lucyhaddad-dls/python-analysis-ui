from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout, 
                               QPushButton,)
from .pre_edge_params import PreEdgeParams
class ProcessingOptions(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addWidget(QLabel("Processing Options"))

        vlayout = QVBoxLayout()

        pre_edge_params = PreEdgeParams(self.parent.data_holder, self)
        vlayout.addWidget(pre_edge_params)
        layout.addLayout(vlayout)

        self.widgets = [pre_edge_params,]

        # hlayout = QHBoxLayout()
        # label = QLabel("Crop Dataset")
        # crop_button = QPushButton("Run")
        # crop_button.setDisabled(True)
        # [hlayout.addWidget(w) for w in [label, crop_button]]
        # layout.addLayout(hlayout)

        # self.all_buttons = [crop_button]

    def refresh_view(self):
        [w.refresh_view() for w in self.widgets]