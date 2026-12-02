from PySide6.QtWidgets import (QComboBox, QListView, QMenu, QWidget,
                               QHBoxLayout, QVBoxLayout, QPushButton)
from PySide6.QtCore import Signal
from functools import partial
from .file_dialog import FileDialogWidget
from .dataview.history_view import HistoryView
from xas_ui.model.data_model import ProcessingStep

class MenuBar(QWidget):
    def __init__(self,
                file_open_signal:None,
                 parent=None):
        super().__init__()
        self.setMaximumHeight(70)

        self.readData = Signal()
        self.showHistory = Signal()
        self.history_view = HistoryView()
        
        layout = QHBoxLayout(); self.setLayout(layout)

        self.file_button = FileDialogWidget(signal=file_open_signal)
        layout.addWidget(self.file_button)

        self.history_button = QPushButton("Show History")
        layout.addWidget(self.history_button)
        self.history_button.clicked.connect(self.on_show_history)

    def on_show_history(self):
        if self.history_view.isVisible():
            self.history_view.hide()
            self.history_button.setText("Show History")
        else:
            self.history_view.show()
            self.history_button.setText("Hide History")

    def update_history(self, data:list[ProcessingStep]|None):
        self.history_view.update_view(data)
  