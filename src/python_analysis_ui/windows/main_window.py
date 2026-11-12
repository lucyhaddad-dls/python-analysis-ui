from PySide6.QtWidgets import QMainWindow, QHBoxLayout, QWidget
from components.file_reader import FileReader
from utils.data import DataHolder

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
        layout.addWidget(self.file_reader)

        self.setLayout(layout)