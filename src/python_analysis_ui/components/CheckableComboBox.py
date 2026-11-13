from PySide6.QtWidgets import (QComboBox, QLabel, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QStandardItemModel, QStandardItem
from typing import Literal

class CheckableComboBox(QComboBox):
    def __init__(self, parent=None,
                mode:Literal["Default", "Radio"]="Default"):
        super().__init__(parent)
        self._mode = mode
        self.view().pressed.connect(self.onItemPressed)

        self.setModel(QStandardItemModel(self))

    def onItemPressed(self, index):

        item = self.model().itemFromIndex(index)
        if item.text() != "":
            if item.checkState() == Qt.CheckState.Checked:
                item.setCheckState(Qt.CheckState.Unchecked)
            else:
                item.setCheckState(Qt.CheckState.Checked)

        if self._mode == "Radio":
            self.checkOtherItems(item.index().row())

    def checkOtherItems(self, current_row:int):
        for i in range(self.model().rowCount()):
            if i != current_row:
                self.model().item(i).setCheckState(Qt.CheckState.Unchecked)
 
    def getCheckedItems(self):
        checked:list[QStandardItem] = []
        for i in range(self.model().rowCount()):
            item = self.model().item(i)
            if item.checkState() == Qt.CheckState.Checked:
                checked.append(item)
        return checked

    def uncheckAll(self):
        for i in range(self.model().rowCount()):
            self.model().item(i).setCheckState(Qt.CheckState.Unchecked)