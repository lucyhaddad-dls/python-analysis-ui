from python_analysis_ui.utils.plotting import Canvas1d, NavigationToolbar2QT
from PySide6.QtWidgets import *


class BasicPlot(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        self.canvas = Canvas1d(self,)
        toolbar = NavigationToolbar2QT(self.canvas)
        layout.addWidget(toolbar)
        layout.addWidget(self.canvas)
        
        self.plot()

    def clear(self):
        self.canvas.ax.clear()

    def plot(self):
        self.clear()
        self.canvas.fig.suptitle("PLACEHOLDER")
        self.canvas.ax.plot([0, 1, 2], [4, 3, 2], "o-")
        self.canvas.draw_idle()

    