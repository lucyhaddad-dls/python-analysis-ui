from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QTextEdit,
                               QDialogButtonBox)


class NameSampleDialog(QDialog):
    def __init__(self, on_save, parent, update_view):
        super().__init__()
        self.setGeometry(350, 500, 400, 70)
        self.setWindowTitle("Save Processed")
        self.parent = parent
        self.update_view = update_view
        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addWidget(QLabel("Name: "))
        self.text = QTextEdit("My Processed Sample")
        layout.addWidget(self.text)
        self.on_save = on_save

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)
        layout.addWidget(buttons)

    def _accept(self):
        name = self.text.toPlainText()
        self.on_save(name)
        self.update_view()
        self.accept()