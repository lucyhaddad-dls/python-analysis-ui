from PySide6.QtWidgets import (QWidget, QHBoxLayout, QPushButton, 
                               QFileDialog)
from analysis_ui.utils.signals import DefaultSignal

class FileReader(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.signals = DefaultSignal()

        layout = QHBoxLayout(); self.setLayout(layout)

        button = QPushButton(text = "Open File(s)")
        layout.addWidget(button)
        button.clicked.connect(self.load_data)

    def load_data(self):
        try:
            filenames, _ = QFileDialog.getOpenFileNames(parent=self,
                                            caption="Select File(s)",
                                            dir="/example_data")
            if filenames:
                if len(filenames) == 1:
                    files = str(filenames[0])
                else:
                    files = [str(f) for f in filenames]
                self.signals.result.emit(files)
            else:
                self.signals.error.emit(IOError("Dialog did not execute."))
        finally:
            self.signals.finished.emit()
            
