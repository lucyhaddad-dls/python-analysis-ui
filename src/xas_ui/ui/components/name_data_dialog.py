from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QTextEdit,
                               QDialogButtonBox)
from xas_ui.misc.signal_utils import WorkerSignals

class NameDataDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setGeometry(350, 500, 400, 70)
        self.setWindowTitle("Save Data")
        self.signals = WorkerSignals()

        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addWidget(QLabel("Name: "))
        self.text = QTextEdit("Processed Data")
        layout.addWidget(self.text)

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)
        layout.addWidget(buttons)

    def _accept(self):
        name = self.text.toPlainText()
        self.signals.result.emit(name)
        self.accept()