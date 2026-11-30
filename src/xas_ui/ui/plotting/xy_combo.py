
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QStackedWidget,
                               QLabel, QTableView, QAbstractItemView,
                               QHeaderView)
from PySide6.QtGui import QStandardItemModel, QStandardItem
from PySide6.QtCore import Qt
from typing import Literal
from functools import partial
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ExpData, ProcData

class PlotCombos(QWidget):
    def __init__(self,
                 parent=None):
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
        
        item:QStandardItem = combo.model().itemFromIndex(indx)
        if item.checkState() == Qt.CheckState.Checked:
            item.setCheckState(Qt.CheckState.Unchecked)
        else: item.setCheckState(Qt.CheckState.Checked)

        if mode == "radio":
            for i in range(combo.model().rowCount()):
                if i != item.index().row():
                    combo.model().item(i).setCheckState(Qt.CheckState.Unchecked)

        self.on_selection_change()

    def set_data(self, data:ExpData|ProcData, combo:QComboBox,
                 default:str, mode:Literal["default", "radio"]):
        combo.clear()

        propdict = data.get_xy_options()
        model = QStandardItemModel(0, 2)
        for k, v in propdict.items():
            for vi in v:
                header = QStandardItem(k)
                itm = QStandardItem()
                itm.setText(vi)
                if default != vi:
                    itm.setCheckState(Qt.CheckState.Unchecked)
                else: itm.setCheckState(Qt.CheckState.Checked)

                header.setText(k)
                model.appendRow([itm, header])

        combo.setModel(model)

        view = QTableView(combo)
        view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        combo.setView(view)
        combo.setCurrentText(default)


        view.verticalHeader().hide(); view.horizontalHeader().hide()
        view.hideColumn(1)
        header = view.horizontalHeader()
        for i in range(header.count()):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)

        view.pressed.connect(partial(self.set_checked, combo, mode))

    
    def get_xy_data(self, data:ExpData|ProcData=None):
        if data is not None:
            self.set_data(data, self.x_combo, data.xlabel, "radio")
            self.set_data(data, self.y_combo, data.ylabel, "default")

        else:
            self.x_combo.clear(); self.y_combo.clear()

    def on_selection_change(self):
        x_checked = []
        y_checked = []
        if self.x_combo.model().rowCount() < 1:
            return
        
        for row in range(self.x_combo.model().rowCount()):
            dtypex: QStandardItem = self.x_combo.model().item(row, 1)
            dtypey: QStandardItem = self.y_combo.model().item(row, 1)
            itmx:QStandardItem = self.x_combo.model().item(row, 0)
            itmy:QStandardItem = self.y_combo.model().item(row, 0)
            if itmx.checkState() == Qt.CheckState.Checked:
                x_checked.append((dtypex.text(), itmx.text()))
            if itmy.checkState() == Qt.CheckState.Checked:
                y_checked.append((dtypey.text(), itmy.text()))

        self.signals.result.emit({"xlabels": x_checked,
                                  "ylabels": y_checked})

        self.signals.finished.emit()

