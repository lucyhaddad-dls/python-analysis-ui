
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QVBoxLayout, 
                               QLabel)

class ShiftDataDialog(QDialog):
    def __init__(self, ):
        super().__init__()
        self.setWindowTitle("Shift Data?")

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("Shift data by calculated values?"))
        layout.addWidget(button_box)
