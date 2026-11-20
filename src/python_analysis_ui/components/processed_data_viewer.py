# something similar to preprocess_data_viewer as a start?

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QListWidget, QComboBox)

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
        
        self.name_list.currentRowChanged.connect(self.on_select_data)

        plot_layout = QVBoxLayout(); layout.addLayout(plot_layout)
        self.plot = DataPlotter(self)
        plot_layout.addWidget(self.plot)
        combo_layout = QHBoxLayout()
        plot_layout.addLayout(combo_layout)
        self.xcombo = QComboBox(); combo_layout.addWidget(self.xcombo)
        self.ycombo = QComboBox(); combo_layout.addWidget(self.ycombo)
        self.ycombo.currentIndexChanged.connect(self.on_combo_change)

        self.update_view()

    def update_view(self):
        # just update names for now.
        # add accordion later for x, y values.
        self.name_list.clear()
        names = self.proc_data.saved_names
        self.name_list.addItems(names)

    def on_select_data(self):
        row = self.name_list.currentIndex()
       
        text = self.name_list.model().itemData(row)
        if len(list(text.items())) == 0:
            return
        
        text = list(text.items())[0][1]

        data_idx = self.proc_data.saved_names.index(text)
        self.data = self.proc_data.saved_spectra[data_idx]

    
        self.plot.plot_data(self.data.energy, self.data.mu,)

        # get x, y data:
        self.xcombo.clear(); self.ycombo.clear()
        self.xcombo.addItem("energy"); self.ycombo.addItem("mu")

        if self.data._get_value("norm") is not None:
            if not isinstance(self.data._get_value("norm"), ValueError):
                self.ycombo.addItem("norm")
        if self.data._get_value("flat") is not None:
            if not isinstance(self.data._get_value("flat"), ValueError):
                self.ycombo.addItem("flat")

    def on_combo_change(self):
        ynew = self.ycombo.currentText()
        yout = self.data._get_value(ynew)
        self.plot.plot_data(self.data.energy, yout)
