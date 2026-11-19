
from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout,
                               QPushButton)
from .processing.crop_data_widget import CropViewWidget
from xas_toolbox.io import XasMeasurement

class ProcessingWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("Processing Options"))

        vlayout = QVBoxLayout()
        crop_params = CropViewWidget(self)
        vlayout.addWidget(crop_params)
        pre_edge_params = QLabel("Placeholder (pre-edge)")
        vlayout.addWidget(pre_edge_params)
        layout.addLayout(vlayout)
        self.widgets = [crop_params,]

    def update_data(self, data:XasMeasurement):
        [widget.update_data(data) for widget in self.widgets]