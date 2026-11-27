from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QDialog, QCheckBox)

from xas_ui.ui.plotting.stacked_data_plot import StackedDataPlot
from xas_ui.model.model import ExpData, ProcData

class XYChecklist(QWidget):
    def __init__(self, xy:list[str], 
                initial:str,
                parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)
        self.checkboxes = []

        for value in xy:
            check = QCheckBox(f"{value}")
            if value == initial:
                check.setChecked(True)

            self.checkboxes.append((value, check))
            layout.addWidget(check)


class ChangeXYDialog(QDialog):
    def __init__(self, data:ExpData|ProcData, parent=None):
        super().__init__()
        self.setGeometry(300, 500, 500, 500)
        self.setWindowTitle("Change X/Y")

        self.data = data

        self.layout = QVBoxLayout(); self.setLayout(self.layout)
        self.layout.addWidget(QLabel("<h3>Change X/Y</h3>"))

        self.setup_layout()


    def setup_layout(self):
        xy_list = self.data.get_xy_options()

        checkbox_layout = QHBoxLayout()
        self.layout.addLayout(checkbox_layout)
        lhs = QVBoxLayout(); rhs = QVBoxLayout()
        checkbox_layout.addLayout(lhs)
        lhs.addWidget(QLabel("X Axis"))
        rhs.addWidget(QLabel("Y Axis"))
        checkbox_layout.addLayout(rhs)

        x_options = XYChecklist(xy_list, self.data.xlabel,)
        y_options = XYChecklist(xy_list, self.data.ylabel,)

        lhs.addWidget(x_options)
        rhs.addWidget(y_options)


        self.plot = StackedDataPlot(self)
        self.layout.addWidget(self.plot)

        self.plot.plot_raw_data(self.data)

    def on_xy_change(self):
        self.plot.plot_raw_data(self.data)