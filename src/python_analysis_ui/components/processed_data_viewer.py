# something similar to preprocess_data_viewer as a start?

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QListWidget)


class ProcessedDataViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.proc_data = parent.proc_data
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("Processed Data"))
        self.name_list = QListWidget()
        layout.addWidget(self.name_list)
        self.update_view()

    def update_view(self):
        # just update names for now.
        # add accordion later for x, y values.
        self.name_list.clear()
        names = self.proc_data.saved_names
        self.name_list.addItems(names)

