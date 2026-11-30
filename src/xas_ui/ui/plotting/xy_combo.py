
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget,
                               QLabel, )

from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData
from xas_ui.ui.components.hidden_combo_box import HiddenComboBox
from typing import Literal

class PlotCombos(QWidget):
    def __init__(self,
                 parent=None,
                 ymode:Literal["default", "radio"]="default",
                 xmode:Literal["default","radio"]="radio"):
        super().__init__()

        self.signals = WorkerSignals()

        layout = QHBoxLayout(); self.setLayout(layout)

        xlayout = QVBoxLayout(); layout.addLayout(xlayout)
        xlayout.addWidget(QLabel('<p style="color:grey">x</p>'))
        self.x_combo = HiddenComboBox(mode=xmode)

        xlayout.addWidget(self.x_combo)

        ylayout = QVBoxLayout(); layout.addLayout(ylayout)
        ylayout.addWidget(QLabel('<p style="color:grey">y</p>'))
        self.y_combo = HiddenComboBox(mode=ymode)
        ylayout.addWidget(self.y_combo)

        self.x_combo.signals.finished.connect(self.on_selection_change)
        self.y_combo.signals.finished.connect(self.on_selection_change)

    def set_data(self, data:ExpData|ProcData):

        props = data.get_xy_options()
        self.x_combo.set_data(props, data.xlabel)
        self.y_combo.set_data(props, data.ylabel)

    def on_selection_change(self):
        self.signals.result.emit({"xlabels": self.x_combo.checked,
                                  "ylabels": self.y_combo.checked})
        self.signals.finished.emit()

