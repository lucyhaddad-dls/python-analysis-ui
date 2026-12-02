from PySide6.QtWidgets import (QFileDialog, QPushButton, QWidget, QHBoxLayout,
                               QApplication,)
from xas_ui.misc.signal_utils import RawDataSignals
from functools import partial

class FileDialogWidget(QWidget):
    def __init__(self, parent=None, 
                 signal:RawDataSignals=None):
        super().__init__()

        layout = QHBoxLayout()
        self.setLayout(layout)
        button = QPushButton("Open File(s)")
        button.setMaximumWidth(150)
        layout.addWidget(button)
        button.clicked.connect(partial(self.on_read_data, signal))

    def on_read_data(self, signal:RawDataSignals):
        filenames, _ = QFileDialog.getOpenFileNames(parent=self,
                                        caption="Select File(s)",
                                        dir="/example_data")
        if filenames:
            if len(filenames) == 1:
                files = str(filenames[0])
            else:
                files = [str(f) for f in filenames]
        
            signal.readNewData.emit(filenames)
            signal.finished.emit()