
from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QStyle,
                             QComboBox, QListWidget, QListWidgetItem)

from xas_ui.model.model import ExpData
from xas_ui.model.data_utils import check_aq_mode
from xas_ui.misc.signal_utils import WorkerSignals
from xas_ui.ui.components.empty_widget import EmptyWidget
from functools import partial

class RawDataViewer(QWidget):
    def __init__(self, mode_signal:WorkerSignals=None, parent=None):
        super().__init__()
        self.setMaximumWidth(300)
        layout = QVBoxLayout(); self.setLayout(layout)
        self.parent = parent

        self.viewSignals = WorkerSignals()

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
        self.set_mode_button.clicked.connect(partial(self.on_mode_change, mode_signal))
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
            self.viewSignals.finished.emit()
        else:
            self.stackview.setCurrentIndex(0)
            pxmap = getattr(QStyle, "SP_TitleBarShadeButton")
            
        self.view_button.setIcon(self.style().standardIcon(pxmap))

    def update_view(self, data:ExpData):
        [w.clear() for w in self.widgets]
        labels = [data.xlabel, data.ylabel]
        [self.widgets[1].addItems(labels)]
        modes = check_aq_mode(data.data)

        modes = filter(lambda m: m != "reference", modes)
        self.widgets[0].addItems(modes)

        initial_mode = data.mode
        if initial_mode is not None:
            self.widgets[0].setCurrentText(initial_mode)
        self.set_mode_button.setDisabled(False)
     
    def on_mode_change(self, signal:WorkerSignals):
        combo:QComboBox = self.widgets[0]
        mode = combo.currentText()
        signal.emit(mode)
