
from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QStyle,
                             QComboBox, QListWidget, QListWidgetItem)

from xas_ui.model.model import ExpData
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
        self.view_signals = WorkerSignals()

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

        combo_layout = QHBoxLayout()
        self.set_mode_button = QPushButton("Set Mode")
        self.set_mode_button.clicked.connect(self.on_mode_change)
        self.set_mode_button.setDisabled(True)
        combo = QComboBox()
        [combo_layout.addWidget(w) for w in [combo, self.set_mode_button]]
        dataview = QListWidget()
        tmp_layout.addLayout(combo_layout)
        tmp_layout.addWidget(dataview)

        self.widgets = [combo, dataview]
        [self.stackview.addWidget(w) for w in [widget, empty]]

    def toggle_view(self):
        if self.stackview.currentIndex() == 0:
            self.stackview.setCurrentIndex(1)
            pxmap = getattr(QStyle, "SP_TitleBarUnshadeButton")
            self.view_signals.finished.emit()
            
        else:
            self.stackview.setCurrentIndex(0)
            pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            
        self.view_button.setIcon(self.style().standardIcon(pxmap))


    def update_view(self, data:ExpData):
        [w.clear() for w in self.widgets]
        labels = [data.xlabel, data.ylabel]
        [self.widgets[1].addItems(labels)]
        # get possible modes and set here.
        modes = check_aq_mode(data.data)

        modes = filter(lambda m: m != "reference", modes)
        self.widgets[0].addItems(modes)

        initial_mode = data.mode
        if initial_mode is not None:
            self.widgets[0].setCurrentText(initial_mode)
        self.set_mode_button.setDisabled(False)
     
    def on_mode_change(self):
        combo:QComboBox = self.widgets[0]
        mode = combo.currentText()
        self.signals.result.emit(mode)
        self.signals.finished.emit()