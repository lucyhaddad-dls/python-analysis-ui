from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QListView, QListWidget, QListWidgetItem)
from PySide6.QtCore import Qt
from PySide6.QtGui import QStandardItemModel, QStandardItem
from typing import Literal

class FileInfoViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        main_layout = QHBoxLayout()

        tmp_label = QLabel("TEST")
        test_layout = QVBoxLayout()
        test_layout.addWidget(tmp_label)

        available = []
        self.available_label = QListWidget()
        self.available_label.addItems(available)
        test_layout.addWidget(self.available_label)

        main_layout.addLayout(test_layout)
        
        self.setLayout(main_layout)

    def on_read_data(self):
        self.available_label.clear()
        if hasattr(self.parent.data_holder, "data"):
            available = self.parent.data_holder.available_measurements
            available = [a[0] for a in available]
            self.available_label.addItems(available)
        


