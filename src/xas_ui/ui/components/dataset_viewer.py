# given a datamodel,
# list raw data + processed data (if any) as a ListView widget:

# this should not emit any signals I don't think?
from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QStyle,
                             QComboBox, QListWidget, QListWidgetItem)
from xas_ui.model.data_model import XYData
from .empty_widget import EmptyWidget
from functools import partial
from typing import Literal

class RawDataViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QVBoxLayout(); self.setLayout(layout)

        combo = QComboBox()
        datasetview = QListWidget()
        [layout.addWidget(w) for w in [combo, datasetview]]
        self.widgets = [combo, datasetview]

    def show_data(self, data:XYData):
        [w.clear() for w in self.widgets]
        labels = [data.xlabel, data.ylabel]
        [self.widgets[1].addItems(labels)]

        # get possible modes and set here.

class ProcDataViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QVBoxLayout(); self.setLayout(layout)

        datasetview = QListWidget()
        layout.addWidget(datasetview)
        self.widgets = [datasetview,]

    def update_data(self, data:XYData):
        [w.clear() for w in self.widgets]
        labels = [data.xlabel, data.ylabel]
        [self.widgets[0].addItems(labels)]


class DatasetViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)

        # heading for raw data
        data_layout = QVBoxLayout(); layout.addLayout(data_layout)
        tmp_layout = QHBoxLayout()
        tmp_layout.addWidget(QLabel("Raw Data"))
        pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
        self.view_raw = QPushButton(icon=self.style().standardIcon(pxmap),
                                    flat=True)
        tmp_layout.addWidget(self.view_raw)
        data_layout.addLayout(tmp_layout)

        self.raw_stackview = QStackedWidget(self)
        data_layout.addWidget(self.raw_stackview)

        widget0 = EmptyWidget()
        widget_raw = RawDataViewer()
        [self.raw_stackview.addWidget(w) for w in [widget0, widget_raw]]
        self.view_raw.clicked.connect(partial(self.toggle_widget_views, "raw"))

        tmp_layout = QHBoxLayout()
        tmp_layout.addWidget(QLabel("Proc. Data"))
        pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
        self.view_proc = QPushButton(icon=self.style().standardIcon(pxmap),
                                            flat=True)
        tmp_layout.addWidget(self.view_proc)
        data_layout.addLayout(tmp_layout)
        
        self.proc_stackview = QStackedWidget(self)
        data_layout.addWidget(self.proc_stackview)
        
        widget0 = EmptyWidget()
        widget_proc = ProcDataViewer()
        [self.proc_stackview.addWidget(w) for w in [widget0, widget_proc]]
        self.view_proc.clicked.connect(partial(self.toggle_widget_views, "proc"))

        self.widgets = {"raw data": widget_raw, "proc data": widget_proc}

    def toggle_widget_views(self, value:Literal["raw", "proc"]="raw"):
        if value == "raw":
            if self.raw_stackview.currentIndex() == 0:
                self.raw_stackview.setCurrentIndex(1)
                pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            else:
                self.raw_stackview.setCurrentIndex(0)
                pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")

            self.view_raw.setIcon(self.style().standardIcon(pxmap))

        if value == "proc":
            if self.proc_stackview.currentIndex() == 0:
                self.proc_stackview.setCurrentIndex(1)
                pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            else:
                self.proc_stackview.setCurrentIndex(0)
                pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")

            self.view_proc.setIcon(self.style().standardIcon(pxmap))


