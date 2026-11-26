from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                               QLabel, QListWidget, QStackedWidget,
                               QStyle, QPushButton)
from .empty_widget import EmptyWidget
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.model.model import ProcData

class ProcDataViewer(QWidget):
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
        dataview = QListWidget()
        tmp_layout.addWidget(dataview)
        self.widgets = [dataview,]
        [self.stackview.addWidget(w) for w in [empty, widget]]

    def update_view(self, data:dict[str,ProcData]|None):
        [w.clear() for w in self.widgets]
        if data is not None:
            keys = list(data.keys())
            if len(keys) == 0: return
            data = data[keys[0]]
            labels = [data.xlabel, data.ylabel]
            [self.widgets[0].addItems(labels)]

    def toggle_view(self):
        if self.stackview.currentIndex() == 0:
            self.stackview.setCurrentIndex(1)
            pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            
        else:
            self.stackview.setCurrentIndex(0)
            pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")

        self.parent.hide_all()
    
        self.view_button.setIcon(self.style().standardIcon(pxmap))

