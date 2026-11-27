# tree view for new processed data:

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                               QLabel, QTreeWidget, QTreeWidgetItem,
                               QStyle, QPushButton, QStackedWidget)
from .empty_widget import EmptyWidget
from xas_ui.model.model import ProcData
from xas_ui.model.signal_utils import WorkerSignals

class ProcessedTreeView(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.setMaximumWidth(300)

        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)

        header = QHBoxLayout(); layout.addLayout(header)
        header.addWidget(QLabel("<h4>Processed Data</h4>"))
        pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
        self.view_button = QPushButton(icon=self.style().standardIcon(pxmap),
                                        flat=True)
        header.addWidget(self.view_button)

        self.stackview = QStackedWidget(self)
        layout.addWidget(self.stackview)
        self.view_button.clicked.connect(self.toggle_view)

        empty = EmptyWidget()
        widget = QWidget()
        tmp_layout = QVBoxLayout(); widget.setLayout(tmp_layout)
        dataview = QTreeWidget(columnCount=1)
        dataview.setHeaderLabel("Saved Datasets")
        tmp_layout.addWidget(dataview)
        self.widgets = {"dataview": dataview, }
        [self.stackview.addWidget(w) for w in [empty, widget]]

    def update_view(self, data:dict[str,ProcData]|None):
        [w.clear() for k, w in self.widgets.items()]
        if data is None: return
        
        keys = list(data.keys())
        if len(keys) == 0: return

        for k, v in data.items():
            data_item = QTreeWidgetItem(self.widgets["dataview"])
            data_item.setText(0, k)
            attrs = list(v.metadata.keys())
            xys = [v.xlabel, v.ylabel]
            
            xy_item = QTreeWidgetItem(data_item)
            xy_item.setText(0, "XY Data")
            for xy in xys:
                tmp = QTreeWidgetItem(xy_item)
                tmp.setText(0, xy)

            if len(attrs) > 0:
                meta_item = QTreeWidgetItem(data_item)
                meta_item.setText(0, "Extra Data")
                for label in attrs:
                    tmp = QTreeWidgetItem(meta_item)
                    tmp.setText(0, label)

    def toggle_view(self):
        if self.stackview.currentIndex() == 0:
            self.stackview.setCurrentIndex(1)
            pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            self.setMaximumHeight(1000)
            
        else:
            self.stackview.setCurrentIndex(0)
            pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
            self.setMaximumHeight(100)
    
        self.view_button.setIcon(self.style().standardIcon(pxmap))

