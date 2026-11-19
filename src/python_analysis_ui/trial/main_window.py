
# simple window with listview + file dialog button

from PySide6.QtWidgets import (QFileDialog, QListWidget, QListWidgetItem,
                               QPushButton, QFileDialog, QWidget,
                                 QHBoxLayout, QVBoxLayout, QMainWindow,
                                 QLabel)
from PySide6.QtCore import (QCoreApplication, Signal, Slot, QObject)

class FileReadSignal(QObject):
    finished = Signal()
    error = Signal(IOError)
    result = Signal(object)

class FileReader(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)
        open_button = QPushButton(text="Open File(s)")
        layout.addWidget(open_button)
        open_button.clicked.connect(self.on_open_files)

        self.io_signals = FileReadSignal()

    @Slot()
    def on_open_files(self)->None:
        try:
            filenames, _ = QFileDialog.getOpenFileNames(parent=self,
                                                        caption="Select File(s)",
                                                        dir="/example_data")
            if filenames:
                if len(filenames) == 1:
                    files = str(filenames[0])
                else:
                    files = [str(f) for f in filenames]

                self.io_signals.result.emit(files)
        
            else:
                self.io_signals.error.emit(IOError("Dialog did not execute."))
        finally:
            self.io_signals.finished.emit()

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QVBoxLayout(); self.setLayout(layout)
        self.file_reader = FileReader(self)
        layout.addWidget(self.file_reader)
        layout.addWidget(QLabel("Placeholder"))
        

class MainWindow(QMainWindow):
    def __init__(self,):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")

        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)

        self.show()