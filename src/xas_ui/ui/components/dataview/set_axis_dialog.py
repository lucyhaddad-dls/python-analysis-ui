from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDialog,)
from xas_ui.ui.components.plotting.stacked_data_plot import StackedDataPlot
from xas_ui.model.model import ProcData, ProcessingResult, ExpData
from xas_ui.misc.signal_utils import WorkerSignals
from xas_ui.model.data_utils import get_xy_mode

from ..hidden_combo_box import HiddenComboBox

class SetAxisDialog(QDialog):
    def __init__(self, data:ProcData|ExpData, parent=None):
        super().__init__()
        # self.setGeometry(300, 500, 500, 500)
        self.setGeometry(2300, 500, 500, 500)
        self.setWindowTitle("Change X/Y")
        self.signals = WorkerSignals()
        self.data = data
        self.xdata = data.xdata
        self.ydata = data.ydata

        self.signals = WorkerSignals()
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h3>Change X/Y</h3>"))

        clayout = QHBoxLayout(); layout.addLayout(clayout)
        xlayout = QVBoxLayout(); clayout.addLayout(xlayout)
        xlayout.addWidget(QLabel('<p style="color:grey">x</p>'))
        self.x_combo = HiddenComboBox(mode="radio")
        xlayout.addWidget(self.x_combo)

        ylayout = QVBoxLayout(); clayout.addLayout(ylayout)
        ylayout.addWidget(QLabel('<p style="color:grey">y</p>'))
        self.y_combo = HiddenComboBox(mode="radio")
        ylayout.addWidget(self.y_combo)

        xy_options = data.get_xy_options()
        self.x_combo.set_data(xy_options, data.xlabel)
        self.y_combo.set_data(xy_options, data.ylabel)
        self.x_combo.signals.finished.connect(self.on_selection_change)
        self.y_combo.signals.finished.connect(self.on_selection_change)

        self.plot = StackedDataPlot(parent=self, combo=False)
        layout.addWidget(self.plot)

        self.plot.plot_data(data.xdata, data.ydata)

        self.save_button = QPushButton("Accept")
        layout.addWidget(self.save_button)
        self.save_button.clicked.connect(self.on_accept)

    def on_selection_change(self):
        xlabel = self.x_combo.checked[0]
        ylabel = self.y_combo.checked[0]

        self.xdata = self.data.value_from_prop(dset=xlabel[0], val=xlabel[1])
        self.ydata = self.data.value_from_prop(dset=ylabel[0], val=ylabel[1])

        mode = get_xy_mode(self.xdata, self.ydata)
        self.plot.plot_data(self.xdata, self.ydata, mode)
        self.xlabel = xlabel[1]
        self.ylabel = ylabel[1]

    def on_accept(self):
        if hasattr(self.data, "metadata"):
            meta = self.data.metadata
        else:
            meta = {}
        res: ProcessingResult = {
            "data": {"xdata":self.xdata, "ydata":self.ydata},
            "meta": meta,
            "info": {"name": "change xy", 
                "parameters":{"xlabel_old": self.data.xlabel, 
                              "xlabel": self.xlabel,
                                "ylabel_old": self.data.ylabel, 
                                "ylabel": self.ylabel}
                    },
            "name": self.data.name,
            "overwrite": True
        }

        self.signals.result.emit(res)
        self.signals.finished.emit()
        self.accept()