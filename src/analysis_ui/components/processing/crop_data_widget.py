from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton)
from xas_toolbox.io import XasMeasurement
from analysis_ui.utils.data_model import get_xy_mode
from analysis_ui.components.plotting.crop_data_plotter import CropData1dPlot, CropDataNdPlot

class CropViewWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QHBoxLayout()
        self.setLayout(layout)
        self.combo = QComboBox()
        self.combo.addItems(["Crop by Plot"])
        # have a "remove scans" option?
        self.combo.setCurrentIndex(0)
        layout.addWidget(self.combo)
        self.button = QPushButton("Crop")
        self.button.setDisabled(True)
        layout.addWidget(self.button)
        self.button.clicked.connect(self.on_button_press)

    def update_data(self, data:XasMeasurement):
        self.data = data
        self.button.setDisabled(False)

    def on_button_press(self):
        if "Plot" in self.combo.currentText():
            mode = get_xy_mode(self.data.energy,
                               self.data.mu)
            if mode == "single":
                self.win = CropData1dPlot()
                self.win.set_data(self.data, "energy", "mu")
     
            else:
                self.win = CropDataNdPlot()
                self.win.set_data(self.data, "energy", "mu")
               
        self.win.show()
                
