from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDialog,)
from xas_ui.ui.components.plotting.plot_widget import PlotWidget
from xas_ui.model.model import ProcData, ProcessingResult, ExpData
from xas_ui.misc.signal_utils import WorkerSignals
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.ui.components.plotting.plot_controller import PlotController

from ..hidden_combo_box import HiddenComboBox

class SetAxisDialog(QDialog):
    def __init__(self, data:ProcData|ExpData, parent=None):
        super().__init__()
        self.setGeometry(300, 500, 500, 500)
        # self.setGeometry(2300, 500, 500, 500)
        self.setWindowTitle("Change X/Y")
        self.signals = WorkerSignals()

        self.data = data
        self.plotdata = PlotController(data.xdata, data.ydata, None,
                                   data.xlabel, data.ylabel)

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

        self.plot = PlotWidget(parent=self, use_combo=False)
        layout.addWidget(self.plot)

        self.plot.plot_data(self.plotdata)

        self.save_button = QPushButton("Accept")
        layout.addWidget(self.save_button)
        self.save_button.clicked.connect(self.on_accept)

    def on_selection_change(self):
        xlabel = self.x_combo.checked[0]
        ylabel = self.y_combo.checked[0]

        xdata = self.data.value_from_prop(dset=xlabel[0], val=xlabel[1])
        ydata = self.data.value_from_prop(dset=ylabel[0], val=ylabel[1])

        self.plotdata = PlotController(xdata, ydata, None, xlabel[1], ylabel[1])

        self.plot.plot_data(self.plotdata)
  
    def on_accept(self):
        if hasattr(self.data, "metadata"):
            meta = self.data.metadata
        else:
            meta = {}
        res: ProcessingResult = {
            "data": {"xdata":self.plotdata.x, "ydata":self.plotdata.y},
            "meta": meta,
            "info": {"name": "change xy", 
                "parameters":{"xlabel_old": self.data.xlabel, 
                              "xlabel": self.plotdata.xlabel,
                                "ylabel_old": self.data.ylabel, 
                                "ylabel": self.plotdata.ylabel}
                    },
            "name": self.data.name,
            "overwrite": True
        }

        self.signals.result.emit(res)
        self.signals.finished.emit()
        self.accept()