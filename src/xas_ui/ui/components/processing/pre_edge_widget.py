from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel)
from xas_ui.model.model import ExpData, ProcData
from xas_ui.ui.plotting.pre_edge_plot import PreEdgePlotter

class PreEdgeWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QHBoxLayout(); self.setLayout(layout)
        self.button = QPushButton("Run"); self.button.setDisabled(True)
        layout.addWidget(self.button)
        self.button.clicked.connect(self.on_button_press)

    def update_data(self, data:ExpData|ProcData):
        self.data = data
        self.button.setDisabled(False)

    def on_button_press(self):
        print("open pre edge window.")
        self.win = PreEdgePlotter(self.data, pre_order=1, post_order=2)
        self.win.show()
        self.win.signals.result.connect(self.parent.save_data)