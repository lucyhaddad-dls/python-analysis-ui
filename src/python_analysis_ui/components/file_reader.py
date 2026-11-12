from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog)

from pathlib import Path
from typing import Literal

class FileReader(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self._file_mode: Literal["single", "multi"] = "single"

        main_layout = QHBoxLayout()

        self.button = QPushButton(text="Open File(s)")
        main_layout.addWidget(self.button)
        self.button.clicked.connect(self.load_files)

        self.setLayout(main_layout)

    def load_files(self):

        filenames, _ = QFileDialog.getOpenFileNames(parent=self, caption="Select File(s)",
                                                    dir="/example_data")
        if filenames:
            if len(filenames) == 1: # expecting a stack of data. if single scan prompt user to load another.
                file_paths = str(filenames[0])
            else: #expecting many single scans / many stacks. open a window for interpolating + stacking the data.
                file_paths = [str(f) for f in filenames]

            self.parent.data_holder.read_data(file_paths)
            self.parent.file_info.on_read_data()
        else:
            raise FileNotFoundError("No files selected/file dialog did not execute.")
