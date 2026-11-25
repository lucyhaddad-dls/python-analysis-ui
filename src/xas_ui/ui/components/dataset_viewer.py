# given a datamodel,
# list raw data + processed data (if any) as a ListView widget:

from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QStyle,
                             QComboBox, QListWidget, QListWidgetItem)
from xas_ui.model.data_model import XYData
from xas_ui.model.data_utils import check_aq_mode
from .empty_widget import EmptyWidget
from xas_ui.model.signal_utils import WorkerSignals

class RawDataViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.setMaximumWidth(300)
        layout = QVBoxLayout(); self.setLayout(layout)
        self.parent = parent

        self.signals = WorkerSignals()

        self.data = None

        header = QHBoxLayout(); layout.addLayout(header)
        header.addWidget(QLabel("<h4>Raw Data</h4>"))
        pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
        self.view_button = QPushButton(icon=self.style().standardIcon(pxmap),
                                    flat=True)
        header.addWidget(self.view_button)

        self.stackview = QStackedWidget(self)
        layout.addWidget(self.stackview)
        self.view_button.clicked.connect(self.toggle_view)

        empty = EmptyWidget()
        widget = QWidget()
        tmp_layout = QVBoxLayout(); widget.setLayout(tmp_layout)
        combo = QComboBox(); dataview = QListWidget()
        [tmp_layout.addWidget(w) for w in [combo, dataview]]
        self.widgets = [combo, dataview]
        [self.stackview.addWidget(w) for w in [widget, empty]]

        combo.currentTextChanged.connect(self.on_mode_change)

    def toggle_view(self):
        if self.stackview.currentIndex() == 0:
            self.stackview.setCurrentIndex(1)
            pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            
        else:
            self.stackview.setCurrentIndex(0)
            pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")

        self.parent.hide_all()
    
        self.view_button.setIcon(self.style().standardIcon(pxmap))

    def show_data(self, data:XYData):
        [w.clear() for w in self.widgets]
        labels = [data.xlabel, data.ylabel]
        [self.widgets[1].addItems(labels)]
        # get possible modes and set here.
        modes = check_aq_mode(data.data)
        modes = filter(lambda m: m != "reference", modes)
        self.widgets[0].addItems(modes)

        initial_mode = data.data.mode
        if initial_mode is not None:
            self.widgets[0].setCurrentText(initial_mode)

    def on_mode_change(self):
        combo:QComboBox = self.widgets[0]
        mode = combo.currentText()
        # on mode change emit a signal that can be picked up by other
        # widgets
        self.signals.result.emit(mode)


class ProcDataViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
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

    def update_data(self, data:XYData):
        [w.clear() for w in self.widgets]
        labels = [data.xlabel, data.ylabel]
        [self.widgets[0].addItems(labels)]

    def toggle_view(self):
        if self.stackview.currentIndex() == 0:
            self.stackview.setCurrentIndex(1)
            pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
            
        else:
            self.stackview.setCurrentIndex(0)
            pxmap = getattr(QStyle, "SP_TitleBarShadeButton")

        self.parent.hide_all()

        self.view_button.setIcon(self.style().standardIcon(pxmap))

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



