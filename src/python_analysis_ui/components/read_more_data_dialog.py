from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QPushButton, QFileDialog,)

from python_analysis_ui.utils.data import DataHolder

class FileReadDialog(QWidget):
    def __init__(self, path:str, data_holder:DataHolder, parent=None):
        super().__init__()
        self.parent = parent
        self.setWindowTitle("Select Mode")
        self.setGeometry(250, 100, 600, 600)

        self.path_init = path
        self.data_holder = data_holder

        layout = QHBoxLayout()
        button = QPushButton(text="Open More File(s)")
        layout.addWidget(button)
        button.clicked.connect(self.load_files)
        self.setLayout(layout)
        

    def load_files(self):
        filenames, _ = QFileDialog.getOpenFileNames(parent=self, caption="Select File(s)",
                                                    dir="/example_data")
        if filenames:
            if len(filenames) == 1:
                file_paths = [self.path_init, str(filenames[0])]

            else:
                file_paths = [[self.path_init].append(str(f) for f in filenames)]
            self.data_holder.read_data(file_paths)
            self.parent.parent.file_info.on_read_data()
            self.close()
        else:
            raise FileNotFoundError("No files selected/file dialog did not execute.")
        