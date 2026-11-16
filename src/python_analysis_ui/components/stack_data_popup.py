# dialog to open for stacking data.
from PySide6.QtWidgets import (QWidget, QDialog, QDialogButtonBox, QVBoxLayout, QLabel)
from python_analysis_ui.utils.data import DataHolder

class StackDialog(QDialog):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.setGeometry(250, 500, 100, 50)
        self.data_holder = data_holder
        self.parent = parent
        self.setWindowTitle("Stack Data")

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(self._accept)
        button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Stack Scans"))
        layout.addWidget(button_box)
        self.setLayout(layout)

    def _accept(self):
        self.data_holder.align_and_stack()
        self.parent.parent.data_holder.data = self.data_holder.data
        self.parent.update_view()
        self.accept()
        
