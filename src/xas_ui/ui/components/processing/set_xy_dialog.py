from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDialog, QCheckBox)
from PySide6.QtCore import Qt
from xas_ui.ui.plotting.stacked_data_plot import StackedDataPlot
from xas_ui.model.model import ProcData, ProcessingResult
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.data_utils import get_xy_mode
from typing import Literal
from functools import partial
import numpy as np

class SetXYDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__()

        self.signals = WorkerSignals()
        layout = QHBoxLayout(); self.setLayout(layout)

        xlayout = QVBoxLayout(); layout.addLayout(xlayout)
        xlayout.addWidget(QLabel('<p style="color:grey">x</p>'))
        self.x_combo = QComboBox()
        xlayout.addWidget(self.x_combo)

        ylayout = QVBoxLayout(); layout.addLayout(ylayout)
        ylayout.addWidget(QLabel('<p style="color:grey">y</p>'))
        self.y_combo = QComboBox()
        ylayout.addWidget(self.y_combo)

    def set_checked(self, combo:QComboBox,
                    mode:Literal["default", "radio"],
                      indx=None):
        if combo.model().rowCount() <= 1:
            return