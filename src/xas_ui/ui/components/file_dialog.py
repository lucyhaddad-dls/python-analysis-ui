from PySide6.QtWidgets import (QFileDialog, QPushButton, QWidget, QHBoxLayout,
                               )
from xas_ui.model.signal_utils import WorkerSignals

class FileDialogWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.signals = WorkerSignals()

        layout = QHBoxLayout()
        self.setLayout(layout)
        button = QPushButton("Open File(s)")
        button.setMaximumWidth(150)
        layout.addWidget(button)
        button.clicked.connect(self.on_read_data)

    def on_read_data(self):
        filenames, _ = QFileDialog.getOpenFileNames(parent=self,
                                        caption="Select File(s)",
                                        dir="/example_data")
        if filenames:
            if len(filenames) == 1:
                files = str(filenames[0])
            else:
                files = [str(f) for f in filenames]
        
        self.signals.result.emit(files)

        self.signals.finished.emit()

    
