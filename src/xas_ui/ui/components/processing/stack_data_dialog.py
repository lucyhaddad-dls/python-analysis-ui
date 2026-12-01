from PySide6.QtWidgets import (QWidget, QDialog, QDialogButtonBox, 
                               QVBoxLayout, QLabel)

class StackDataDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__()
        # self.setGeometry(300, 500, 100, 50)
        self.setGeometry(2300, 500, 100, 50)
        self.setWindowTitle("Stack Data")

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Stack Scans"))
        layout.addWidget(button_box)
        self.setLayout(layout)
