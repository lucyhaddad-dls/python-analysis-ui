from PySide6.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QDialog, 
                               QDialogButtonBox, QLabel)
from .CheckableComboBox import CheckableComboBox
from PySide6.QtCore import Qt


class SetModeWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QVBoxLayout()
        self.combo = CheckableComboBox(mode="Radio")
        self.button = QPushButton("Set Prinicpal Measurement")
        self.button.setDisabled(True)
        [layout.addWidget(w) for w in [self.combo, self.button]]

        self.setLayout(layout)

        self.update_options()

        self.button.clicked.connect(self.set_principal_mode)

    def update_options(self):
        self.combo.clear()
        if hasattr(self.parent.data_holder, "data"):
            self.button.setDisabled(False)
            available = self.parent.data_holder.available_measurements
            self.combo.addItems([a[0] for a in available if a[0] != "reference"])
            if hasattr(self.parent.data_holder.data, "mode"):
                _text = self.parent.data_holder.data.mode
                for row in range(self.combo.model().rowCount()):
                    if self.combo.model().item(row).text() == _text:
                        self.combo.setCurrentIndex(row)
                        self.combo.model().item(row).setCheckState(Qt.CheckState.Checked)
                        break      
        else:
            self.button.setDisabled(True)
      
    def set_principal_mode(self):
        selected = self.combo.getCheckedItems()
        if len(selected) > 0:
            selected = self.combo.getCheckedItems()[0].text()
            dialog = ModeDialog(mode=selected)
            if dialog.exec():
                self.parent.data_holder.mode = selected
                self.parent.update_mode()
        else:
            return
         
class ModeDialog(QDialog):
    def __init__(self, mode:str):
        super().__init__()
        self.setGeometry(500, 500, 100, 100)
        self.setWindowTitle("Select Mode")
        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"Set {mode} as principal data acquisition mode?"))
        layout.addWidget(button_box)
        self.setLayout(layout)

