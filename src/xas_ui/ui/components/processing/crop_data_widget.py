from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton)
from xas_ui.ui.plotting.crop_data_plot import CropDataNdPlot, CropData1dPlot
from xas_ui.model.model import ExpData, ProcData
from functools import partial

class CropDataWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QHBoxLayout()
        self.setLayout(layout)
        self.combo = QComboBox()
        # have a "remove scans" option?
        self.combo.setCurrentIndex(0)
        layout.addWidget(self.combo)
        self.button = QPushButton("Crop")
        self.button.setDisabled(True)
        layout.addWidget(self.button)
        self.button.clicked.connect(self.on_button_press)

    def update_data(self, data:ExpData|ProcData):
        self.data = data
        self.combo.clear()
        self.combo.addItems(["Crop by Plot", "Crop by Index"])
        self.button.setDisabled(False)

    def on_button_press(self):
        if "Plot" in self.combo.currentText():
            mode = self.data.xy_mode
            if mode == "single":
                self.win = CropData1dPlot()
                self.win.set_data(self.data)     
            else:
                self.win = CropDataNdPlot()
                self.win.set_data(self.data)
            self.win.show()
            self.win.signals.result.connect(partial(self.parent.save_data, "crop"))
        else:
            print("not yet implemented.")
               