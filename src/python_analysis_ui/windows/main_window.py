from PySide6.QtWidgets import QMainWindow, QHBoxLayout, QWidget, QVBoxLayout
from python_analysis_ui.components.file_reader import FileReader
from python_analysis_ui.utils.data import DataHolder
from python_analysis_ui.components.file_info_viewer import FileInfoPanel

class MainWindow(QMainWindow):
    def __init__(self, data_holder:DataHolder):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")

        self.main_widget = MainTab(data_holder, self)
        self.setCentralWidget(self.main_widget)
        
        self.show()

class MainTab(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        layout = QHBoxLayout()

        self.data_holder = data_holder # all child widgets can call parent.data_holder to access data.

        self.file_reader = FileReader(self)
        self.file_info = FileInfoPanel(self)
        file_layout = QVBoxLayout()
        file_layout.addWidget(self.file_reader)
        file_layout.addWidget(self.file_info)
        layout.addLayout(file_layout)

        self.setLayout(layout)