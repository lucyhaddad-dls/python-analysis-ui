from PySide6.QtWidgets import (QWidget, QDialog, QDialogButtonBox, 
                               QVBoxLayout, QLabel)
from analysis_ui.utils.signals import DefaultSignal

class StackDataDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__()
        self.setGeometry(250, 500, 100, 50)
        self.setWindowTitle("Stack Data")
        self.signals = DefaultSignal()

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(self._accept)
        button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Stack Scans"))
        layout.addWidget(button_box)
        self.setLayout(layout)

    def _accept(self):
        try:
            self.signals.result.emit("Stack Data")
        finally:
            self.signals.finished.emit()
            self.accept()