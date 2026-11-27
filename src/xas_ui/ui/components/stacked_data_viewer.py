from PySide6.QtWidgets import (QWidget, QVBoxLayout,
                               )

from .raw_data_viewer import RawDataViewer

from .processed_tree_view import ProcessedTreeView

class DatasetViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.setMaximumHeight(300)

        layout = QVBoxLayout(); self.setLayout(layout)
        
        data_layout = QVBoxLayout(); layout.addLayout(data_layout)
        tmp_layout = QVBoxLayout(); layout.addLayout(tmp_layout)

        widget_raw = RawDataViewer(self); tmp_layout.addWidget(widget_raw)
        widget_proc = ProcessedTreeView(self); tmp_layout.addWidget(widget_proc)
        # should make this into a TreeView widget later.
        self.widgets = {"raw data": widget_raw, "proc data": widget_proc}

  