from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QTextEdit,
                               QDialogButtonBox, QHBoxLayout,
                               QCheckBox)
from PySide6.QtCore import Qt
from xas_ui.model.signal_utils import WorkerSignals

class SaveDataDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__()
        # self.setGeometry(350, 500, 400, 70)
        self.setGeometry(2350, 500, 400, 70)
        self.setWindowTitle("Save Processed")
        self.signals = WorkerSignals()

        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addWidget(QLabel("Name: "))
        self.text = QTextEdit("My Processed Sample")
        layout.addWidget(self.text)

        button_layout = QHBoxLayout()
        layout.addLayout(button_layout)
        button = ( QDialogButtonBox.StandardButton.Ok | 
                  QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)
        button_layout.addWidget(buttons)

        self.overwrite = QCheckBox("Overwrite Current Processed")
        self.overwrite.setCheckState(Qt.CheckState.Checked)
        button_layout.addWidget(self.overwrite)

    def _accept(self):
        info = {"name": self.text.toPlainText(), 
                "overwrite":self.overwrite.checkState() is Qt.CheckState.Checked}
        self.signals.result.emit(info)
        self.signals.finished.emit()
        self.accept()
