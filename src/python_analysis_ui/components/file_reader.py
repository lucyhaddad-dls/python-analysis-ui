from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog)

from pathlib import Path
from typing import Literal

class FileReader(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        self._file_mode: Literal["single", "multi"] = "single"

        self._file_paths: str | list[str] | None = None

        main_layout = QHBoxLayout()

        self.button = QPushButton(text="Open File(s)")
        main_layout.addWidget(self.button)
        self.button.clicked.connect(self.load_files)

        self.setLayout(main_layout)

    @property
    def file_mode(self):
        return self._file_mode

    @file_mode.setter
    def file_mode(self, value:Literal["single", "multi"]):
        self._file_mode = value
        if self.file_mode == "multi":
            self.read_multi_files()
        else:
            self.read_single_file()

    def load_files(self):

        filenames, _ = QFileDialog.getOpenFileNames(parent=self, caption="Select File(s)",
                                                    filter="*.nxs, *.dat, *.xdi", directory="/example_data")
        if filenames:
            if len(filenames) == 1: # expecting a stack of data. if single scan prompt user to load another.
                self.file_mode = "single"
                self._file_paths = str(filenames[0])
            else: #expecting many single scans / many stacks. open a window for interpolating + stacking the data.
                self.file_mode = "multi"
                self._file_paths = [str(f) for f in filenames]
        else:
            self._file_paths = None

    def read_single_file(self):
        if self._file_paths is None:
            raise ValueError("No files selected")

        # set _file_paths back to None?

    def read_multi_files(self):
        if self._file_paths is None:
            raise ValueError("No files selected.")

        # set _file_paths back to None?