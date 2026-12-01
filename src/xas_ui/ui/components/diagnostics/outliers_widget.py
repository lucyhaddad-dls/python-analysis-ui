from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               )
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from .outlier_scans_dialog import OutlierScansDialog
from .outlier_points_dialog import OutlierPointsDialog


class OutliersWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QHBoxLayout(); self.setLayout(layout)

        self.scan_mode_combo = QComboBox()
        layout.addWidget(self.scan_mode_combo)

        self.button = QPushButton("Run"); self.button.setDisabled(True)
        layout.addWidget(self.button)
        self.button.clicked.connect(self.on_button_press)

    def update_data(self, data:ExpData|ProcData):
        self.data = data
        self.button.setDisabled(False)
        if data.xy_mode == "single":
            self.scan_mode_combo.clear()
            self.scan_mode_combo.addItem("Outlier Points")
        else:
            self.scan_mode_combo.clear()
            self.scan_mode_combo.addItems(["Outlier Points", "Outlier Scans"])

    def on_button_press(self):
        mode = self.scan_mode_combo.currentText()
        if "scan" in mode.lower():
            self.win = OutlierScansDialog(data=self.data)
        if "points" in mode.lower():
            self.win = OutlierPointsDialog(data=self.data)
        self.win.show()
        # self.win.signals.result.connect(self.parent.save_data)