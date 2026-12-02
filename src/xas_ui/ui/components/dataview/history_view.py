# temporary view of the processing history:

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout,
                               QListWidget, QLabel, QTreeWidget,
                               QTreeWidgetItem, QDialog)
from xas_ui.model.model import ProcessingStep
from PySide6.QtCore import Signal, QObject

class HistoryView(QDialog):
    def __init__(self, parent=None):
        super().__init__()
        layout = QVBoxLayout()
        # self.setGeometry(300, 250, 300, 500)
        self.setGeometry(2300, 250, 300, 500)
        self.setLayout(layout)


        layout.addWidget(QLabel("<h4>Processing History</h4>"))

        self.treeview = QTreeWidget(columnCount=2)
        self.treeview.setHeaderLabels(["Steps", "Params"])
        layout.addWidget(self.treeview)


    def update_view(self, data:None|list[ProcessingStep]):
        self.treeview.clear()
        if data is not None:
            for step in data:
                step_base = QTreeWidgetItem(self.treeview)
                step_base.setText(0, step["name"])
                params = step["parameters"]
                for k, v in params.items():
                    step_param = QTreeWidgetItem(step_base)
                    step_param.setText(0, k)
                    step_param.setText(1, str(v))