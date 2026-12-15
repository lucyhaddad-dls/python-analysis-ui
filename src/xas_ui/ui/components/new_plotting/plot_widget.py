
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                              QStackedWidget)
from .line_plot import LinePlot
from .roi_widget import RoiWidget
from .plot_controller import PlotController


class PlotWidget(QWidget):
    def __init__(self, use_combo:bool=False,
                 parent=None):
        super().__init__()
        self.parent = parent
        self._use_combo = use_combo

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout(); self.setLayout(layout)

        plot1d = LinePlot(self); plotnd = RoiWidget(self)
