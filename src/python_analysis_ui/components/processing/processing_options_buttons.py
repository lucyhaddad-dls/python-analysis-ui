from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout, 
                               QPushButton,)
from .pre_edge_params import PreEdgeParams
from .crop_data import CropView

class ProcessingOptions(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addWidget(QLabel("Processing Options"))

        vlayout = QVBoxLayout()

        crop_params = CropView(self, self.parent)
        vlayout.addWidget(crop_params)

        pre_edge_params = PreEdgeParams(self.parent.data_holder, 
                                        self.parent.proc_data, self)
        vlayout.addWidget(pre_edge_params)

        layout.addLayout(vlayout)

        self.widgets = [pre_edge_params, crop_params]

    def update_view(self):
        [w.update_view() for w in self.widgets]