from PySide6.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QDialog, 
                               QDialogButtonBox, QLabel, QComboBox)
from analysis_ui.utils.data_model import check_available_mode
from xas_toolbox.io import XasMeasurement
from analysis_ui.utils.signals import DefaultSignal

class ModeSetter(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.signals = DefaultSignal()

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("Change Principal Mode"))
        self.mode_combo = QComboBox()
        layout.addWidget(self.mode_combo)

        self.mode_combo.currentTextChanged.connect(self.update_mode)

    def update_view(self, data:XasMeasurement):
        self.mode_combo.clear()
        modes = check_available_mode(data)
        modes = [m[0] for m in modes if "reference" not in m[0]]

        self.mode_combo.addItems(modes)
        default = data.mode
        self.mode_combo.setCurrentText(default)
        if len(modes) == 1:
            self.mode_combo.setDisabled(True)

    def update_mode(self):
        try:
            mode = self.mode_combo.currentText()
            self.signals.result.emit(mode)
        finally:
            self.signals.finished.emit()