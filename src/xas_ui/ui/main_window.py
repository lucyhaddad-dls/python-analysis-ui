from PySide6.QtWidgets import (QMainWindow, QHBoxLayout, QVBoxLayout, QWidget,
                               QLabel)

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QHBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("HI!"))
        

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")
        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.show()