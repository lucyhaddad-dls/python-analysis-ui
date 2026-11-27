from PySide6.QtWidgets import (QWidget, QVBoxLayout,
                               )

from .raw_data_viewer import RawDataViewer
from .proc_data_viewer import ProcDataViewer

class DatasetViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.setMaximumHeight(300)

        layout = QVBoxLayout(); self.setLayout(layout)
        
        data_layout = QVBoxLayout(); layout.addLayout(data_layout)
        tmp_layout = QVBoxLayout(); layout.addLayout(tmp_layout)

        widget_raw = RawDataViewer(self); tmp_layout.addWidget(widget_raw)
        widget_proc = ProcDataViewer(self); tmp_layout.addWidget(widget_proc)

        # should make this into a TreeView widget later.
        self.widgets = {"raw data": widget_raw, "proc data": widget_proc}

    def hide_all(self):
        if self.widgets["raw data"].stackview.currentIndex() == 1 and \
        self.widgets["proc data"].stackview.currentIndex() == 0:
            self.setMaximumHeight(200)
        else:
            self.setMaximumHeight(300)

