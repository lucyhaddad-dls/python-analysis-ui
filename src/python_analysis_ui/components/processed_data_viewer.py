# something similar to preprocess_data_viewer as a start?

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QListWidget)

from .plotting.data_plot import DataPlotter

class ProcessedDataViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.proc_data = parent.proc_data

        layout = QHBoxLayout(); self.setLayout(layout)

        tmp_layout = QVBoxLayout(); layout.addLayout(tmp_layout)
        tmp_layout.addWidget(QLabel("Processed Data"))
        self.name_list = QListWidget()
        tmp_layout.addWidget(self.name_list)
        self.update_view()
        self.name_list.currentRowChanged.connect(self.on_select_data)

        self.plot = DataPlotter(self)
        layout.addWidget(self.plot)

    def update_view(self):
        # just update names for now.
        # add accordion later for x, y values.
        self.name_list.clear()
        names = self.proc_data.saved_names
        self.name_list.addItems(names)

    def on_select_data(self):
        row = self.name_list.currentIndex()
       
        text = self.name_list.model().itemData(row)
        text = list(text.items())[0][1]

        data_idx = self.proc_data.saved_names.index(text)
        data = self.proc_data.saved_spectra[data_idx]

        self.plot.plot_data(data.energy, data.mu,)
