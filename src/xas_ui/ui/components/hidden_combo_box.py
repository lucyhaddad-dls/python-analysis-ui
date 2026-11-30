from PySide6.QtWidgets import (QComboBox, QTableView,
                               QAbstractItemView, QHeaderView)
from PySide6.QtGui import QStandardItemModel, QStandardItem
from PySide6.QtCore import Qt
from typing import Literal
from xas_ui.model.signal_utils import WorkerSignals

class HiddenComboBox(QComboBox):
    def __init__(self, mode:Literal["default", "radio"]="default",
                  parent=None):
        super().__init__()
        self.mode = mode
        self.signals = WorkerSignals()


    def set_data(self, items:dict[str, list[str]], default:str):
        self.clear()
        model = QStandardItemModel(0, 2)
        for k, v in items.items():
            for vi in v:
                header = QStandardItem(k)
                itm = QStandardItem()
                itm.setText(vi)
                if default != vi:
                    itm.setCheckState(Qt.CheckState.Unchecked)
                else: itm.setCheckState(Qt.CheckState.Checked)

                header.setText(k)
                model.appendRow([itm, header])

        self.setModel(model)
        view = QTableView(self)
        view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setView(view)
        self.setCurrentText(default)
        view.verticalHeader().hide(); view.horizontalHeader().hide()
        view.hideColumn(1)
        header = view.horizontalHeader()
        for i in range(header.count()):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)

        self.checked = [("main", default)]
        view.pressed.connect(self.set_checked)

    def set_checked(self, index):
        if self.model().rowCount() <= 1:
            return
        
        item:QStandardItem = self.model().itemFromIndex(index)

        if item.checkState() == Qt.CheckState.Checked:
            item.setCheckState(Qt.CheckState.Unchecked)
        else:
            item.setCheckState(Qt.CheckState.Checked)

        if self.mode == "radio":
            for i in range(self.model().rowCount()):
                if i != item.index().row():
                    self.model().item(i).setCheckState(Qt.CheckState.Unchecked)

        self.on_selection_change()

    def on_selection_change(self):
        checked_vals = []
        if self.model().rowCount() > 0:
            for row in range(self.model().rowCount()):
                val_hidden:QStandardItem = self.model().item(row, 1)
                val_shown:QStandardItem = self.model().item(row, 0)
                if val_shown.checkState() == Qt.CheckState.Checked:
                    checked_vals.append((val_hidden.text(), val_shown.text()))

        
        self.checked = checked_vals
   
        self.signals.finished.emit()