from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QListView, QListWidget, QListWidgetItem, QTreeWidgetItem, QTreeWidget,
                               QPushButton, QDialog, QDialogButtonBox, )
from PySide6.QtCore import Qt
from PySide6.QtGui import QStandardItemModel, QStandardItem
from typing import Literal
from python_analysis_ui.utils.data import DataHolder

class ModeDialog(QDialog):
    def __init__(self, mode:str):
        super().__init__()
        self.setWindowTitle("Select Mode")
        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"Set {mode} as principal data acquisition mode?"))
        layout.addWidget(button_box)
        self.setLayout(layout)

class StackPopUp(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.setGeometry(250, 100, 600, 600)
        main_layout = QVBoxLayout()
        self.parent = parent

        self.data_holder = data_holder

        self.mode_tree = QTreeWidget(columnCount=1)
        self.mode_tree.setHeaderLabel("Set Principal Dataset")
        main_layout.addWidget(self.mode_tree)

        button_layout = QHBoxLayout()
        mode_button = QPushButton("Set Value")
        self.stack_button = QPushButton("Stack Datasets")
        self.stack_button.setDisabled(True)
        [button_layout.addWidget(w) for w in [mode_button, self.stack_button]]
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        self.on_setup()

        mode_button.clicked.connect(self.on_select_mode)
        self.stack_button.clicked.connect(self.on_select_stack)

    def on_setup(self):
        self.mode_tree.clear()
        if hasattr(self.data_holder, "data"):
            x = self.data_holder.data.energy
            available = self.data_holder.available_measurements
            for mode in available:
                item = QTreeWidgetItem(self.mode_tree)
                item.setText(0, mode[0])
                item.setCheckState(0, Qt.CheckState.Unchecked)
            
                mu_shape = QTreeWidgetItem(item)
                mu_shape.setText(0, f"mu shape = {mode[-1]}")
                x_shape = QTreeWidgetItem(item)
                x_shape.setText(0, f"energy shape = {x.shape}")

    def on_select_mode(self):
        selected = None
        for row in range(self.mode_tree.model().rowCount()):
            indx = self.mode_tree.model().index(row, 0)
            item = self.mode_tree.itemFromIndex(indx)
            if item.checkState(0) == Qt.CheckState.Checked:
                selected = item.text(0)
                break
        dialog = ModeDialog(mode=selected)
        if dialog.exec():
            self.data_holder.mode = selected
            self.stack_button.setDisabled(False)
        else:
            self.stack_button.setDisabled(True)

    def on_select_stack(self):
        self.data_holder.align_and_stack()
        self.hide()
        # update the parent FileInfoPanel!
            

class FileInfoPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        main_layout = QHBoxLayout()

        tmp_label = QLabel("File View Panel (placeholder)")
        test_layout = QVBoxLayout()
        test_layout.addWidget(tmp_label)
        main_layout.addLayout(test_layout)
        
        self.setLayout(main_layout)

    def on_read_data(self):
        # show the pop up viewer.
        self.stack_pop_up = StackPopUp(self.parent.data_holder, self)
        self.stack_pop_up.show()
 