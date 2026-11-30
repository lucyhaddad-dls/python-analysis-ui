
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget,
                               QLabel, QTableView, QAbstractItemView,
                               QHeaderView)
from PySide6.QtGui import QStandardItemModel, QStandardItem
from typing import Literal
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData

class PlotCombos(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QHBoxLayout(); self.setLayout(layout)

        xlayout = QVBoxLayout(); layout.addLayout(xlayout)
        xlayout.addWidget(QLabel('<p style="color:grey">x</p>'))
        self.x_combo = QComboBox()
        xlayout.addWidget(self.x_combo)

        ylayout = QVBoxLayout(); layout.addLayout(ylayout)
        ylayout.addWidget(QLabel('<p style="color:grey">y</p>'))
        self.y_combo = QComboBox()
        ylayout.addWidget(self.y_combo)

    def set_data(self, data:ExpData|ProcData, combo:QComboBox):
        combo.clear()

        if isinstance(data, ExpData):
            propdict = data.get_xy_options()
            model = QStandardItemModel(0, 2)
            for k, v in propdict.items():
                for vi in v:
                    header = QStandardItem(k)
                    itm = QStandardItem()
                    itm.setText(vi)
                    header.setText(k)
                    model.appendRow([itm, header])

            combo.setModel(model)
  
            view = QTableView(combo)
            view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

            combo.setView(view)

            view.verticalHeader().hide(); view.horizontalHeader().hide()
            view.hideColumn(1)
            header = view.horizontalHeader()
            for i in range(header.count()):
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch )
        
    def get_xy_data(self, data:ExpData|ProcData):
        for combo in [self.x_combo, self.y_combo]:
            self.set_data(data, combo)

