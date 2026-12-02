from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QStackedWidget, QStyle, QPushButton)
from PySide6.QtCore import Signal
from xas_ui.ui.components.empty_widget import EmptyWidget

from .raw_data_view import RawDataViewer
from .proc_data_view import ProcDataView
from xas_ui.misc.signal_utils import RawDataSignals

class StackedDataView(QWidget):
    def __init__(self, mode_signal:Signal, parent=None):
        super().__init__()
        self.setMaximumHeight(50)

        layout = QVBoxLayout(); self.setLayout(layout)
        tmp = QHBoxLayout(); layout.addLayout(tmp)

        tmp.addWidget(QLabel("<h4>Dataset Info</h4>"))
        pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
        self.view_button = QPushButton(icon=self.style().standardIcon(pxmap),
                                    flat=True)
        tmp.addWidget(self.view_button)

        self.stackview = QStackedWidget(); layout.addWidget(self.stackview)
        empty = EmptyWidget()
        widget = QWidget(); tlayout = QHBoxLayout()
        widget.setLayout(tlayout)
        
        data_layout = QHBoxLayout(); tlayout.addLayout(data_layout)
        tmp_layout = QHBoxLayout(); tlayout.addLayout(tmp_layout)

        widget_raw = RawDataViewer(parent=self, mode_signal=mode_signal)
        tmp_layout.addWidget(widget_raw)
        widget_proc = ProcDataView(self); tmp_layout.addWidget(widget_proc)

        widget_raw.viewSignals.finished.connect(self.collapse_view)
        widget_proc.viewSignals.finished.connect(self.collapse_view)
   
        self.widgets = {"raw data": widget_raw, "proc data": widget_proc}

        [self.stackview.addWidget(w) for w in [empty, widget]]
        self.view_button.clicked.connect(self.toggle_view)

    def toggle_view(self, ):
        if self.stackview.currentIndex() == 0:
            self.stackview.setCurrentIndex(1)
            pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            self.setMaximumHeight(300)
        else:
            self.stackview.setCurrentIndex(0)
            pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
            self.setMaximumHeight(50)

        self.view_button.setIcon(self.style().standardIcon(pxmap))

    def collapse_view(self,):
        raw_idx = self.widgets["raw data"].stackview.currentIndex()
        proc_idx = self.widgets["proc data"].stackview.currentIndex()
        if [raw_idx, proc_idx] == [1, 1]:
            self.toggle_view()