from PySide6.QtWidgets import (QFileDialog, QPushButton, QWidget, QHBoxLayout,
                               QApplication,)
from xas_ui.misc.signal_utils import RawDataSignals
from functools import partial

class FileDialogWidget(QWidget):
    def __init__(self, parent=None, 
                 signal:RawDataSignals=None):
        super().__init__()

        self._inital_paths = None

        layout = QHBoxLayout()
        self.setLayout(layout)
        self.button = QPushButton("Open File(s)")
        self.button.setMaximumWidth(150)
        layout.addWidget(self.button)
        self.button.clicked.connect(partial(self.on_read_data, signal))

    def on_read_data(self, signal:RawDataSignals, ):
        filenames, _ = QFileDialog.getOpenFileNames(parent=self,
                                        caption="Select File(s)",
                                        dir="/example_data")
        if filenames:
            if len(filenames) == 1:
                files = str(filenames[0])
            else:
                files = [str(f) for f in filenames]

        if self._inital_paths is not None:
            if isinstance(files, str):
                if isinstance(self._inital_paths, str):
                    files = [self._inital_paths, files]
                else: self._inital_paths.append(files)
            if isinstance(files, list):
                if isinstance(self._inital_paths, str):
                    files.insert(0, self._inital_paths)
                else:
                    self._inital_paths.extend(files)
        
        signal.readNewData.emit(files)
        signal.finished.emit()