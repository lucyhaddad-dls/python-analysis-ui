
from PySide6.QtWidgets import (QMainWindow, QHBoxLayout, QVBoxLayout, QWidget,
                               QLabel)
from analysis_ui.components.file_reader import FileReader
from analysis_ui.components.mode_setter import ModeSetter
from analysis_ui.components.raw_data_view import RawDataView

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QHBoxLayout(); self.setLayout(layout)
        
        split_layout = QVBoxLayout(); layout.addLayout(split_layout)

        file_layout = QVBoxLayout(); split_layout.addLayout(file_layout)
        hlayout = QHBoxLayout(); file_layout.addLayout(hlayout)
        self.file_reader = FileReader(self)
        self.file_reader.setMaximumHeight(100)
        self.mode_setter = ModeSetter(self)
        self.mode_setter.setMaximumHeight(100)
        [hlayout.addWidget(w) for w in [self.file_reader, self.mode_setter]]

        self.raw_data_view = RawDataView(self)
        split_layout.addWidget(self.raw_data_view)
        


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")

        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.show()

