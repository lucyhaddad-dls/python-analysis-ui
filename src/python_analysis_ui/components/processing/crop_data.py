
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QStackedWidget, QStyle, QDialog,
                               QDialogButtonBox, QTextEdit)
from python_analysis_ui.utils.data import make_new_spectrum
from ..empty_widget import EmptyWidget
from python_analysis_ui.utils.__xas_toolbox import crop_xy # hack for now.
from ..save_data_dialog import NameSampleDialog
from ..plotting.crop_data_plot import CropDataNdPlot, CropData1dPlot
from python_analysis_ui.utils.data import get_xy_mode

class EnergyCropDialog(QDialog):
    def __init__(self, parent=None, base=None):
        super().__init__()
        self.setGeometry(300, 500, 500, 80)
        self.setWindowTitle("Crop by Energy")
        self.parent = parent
        self.base = base
        self.data_holder = base.data_holder
        self.proc_data = base.proc_data
        self.update_parent_view = base.update_widgets

        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addWidget(QLabel("Crop by Energy"))

        minmaxlayout = QHBoxLayout()

        minE = round(self.data_holder.data.energy.min(), 3)
        maxE = round(self.data_holder.data.energy.max(), 3)
        tmp_layout = QHBoxLayout()
        tmp_layout.addWidget(QLabel("Min. Energy"))
        min_comp = QTextEdit(str(minE))
        min_comp.setMaximumHeight(20)
        tmp_layout.addWidget(min_comp)
        minmaxlayout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        tmp_layout.addWidget(QLabel("Max. Energy"))
        max_comp = QTextEdit(str(maxE))
        max_comp.setMaximumHeight(20)
        tmp_layout.addWidget(max_comp)
        minmaxlayout.addLayout(tmp_layout)

        layout.addLayout(minmaxlayout)

        self.range_widgets = [min_comp, max_comp]

        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        buttons = QDialogButtonBox(button)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self._accept)
        layout.addWidget(buttons)
        
    def _accept(self):
        minE = float(self.range_widgets[0].toPlainText())
        maxE = float(self.range_widgets[1].toPlainText())

        x, y = crop_xy(self.data_holder.data.energy, self.data_holder.data.mu,
                       (minE, maxE),  mode="value")

        self.new_measurement = make_new_spectrum(x=x, y=y, original_data=self.data_holder.data)
        self.window = NameSampleDialog(on_save=self.on_save, 
                                       parent=self, update_view=self.update_parent_view)
        self.window.show()
        self.accept()

    def on_save(self, name:str):
        self.proc_data.add_data(self.new_measurement, name)


class CropViewWidget(QWidget):
    def __init__(self, parent=None, base=None):
        super().__init__()
        self.parent = parent
        self.base = base
        self.data_holder = base.data_holder
        self.proc_data = base.proc_data

        layout = QHBoxLayout()
        self.setLayout(layout)
        self.combo = QComboBox()
        self.combo.addItems(["Crop to Energy Values", "Crop by Plot"])
        # have a "remove scans" option?
        self.combo.setCurrentIndex(1)
        layout.addWidget(self.combo)
        self.button = QPushButton("Crop")
        self.button.setDisabled(True)
        layout.addWidget(self.button)
        self.button.clicked.connect(self.on_button_press)

    def update_view(self):
        if hasattr(self.data_holder, "data") and \
        self.data_holder.data is not None:
            
            self.button.setDisabled(False)
        else:
            self.button.setDisabled(True)

    def on_button_press(self):
        if "Energy Values" in self.combo.currentText():
            self.win = EnergyCropDialog(self, self.base)
     
        if "Plot" in self.combo.currentText():
            mode = get_xy_mode(self.data_holder.data.energy,
                               self.data_holder.data.mu)
            if mode == "single":
                self.win = CropData1dPlot(self.data_holder.data,
                                    "energy", "mu", 
                                    self, self.base)
            else:
                self.win = CropDataNdPlot(self.data_holder.data, "energy",
                                          "mu",
                                          self, self.base)
        self.win.show()
                

class CropView(QWidget):
    def __init__(self, parent=None, base=None):
        super().__init__()
        self.data_holder = base.data_holder

        layout = QVBoxLayout()
        self.setLayout(layout)

        self.stackview = QStackedWidget(self)

        layout0 = QHBoxLayout()
        layout0.addWidget(QLabel("Crop Data"))
        pixmapi = getattr(QStyle, "SP_TitleBarUnshadeButton")
        self.view_button = QPushButton( icon=self.style().standardIcon(pixmapi),
                                    flat=True)
        self.view_button.clicked.connect(self.change_current_view)
        layout0.addWidget(self.view_button)
        layout.addLayout(layout0)
        layout.addWidget(self.stackview)

        widget0 = EmptyWidget(self)
        widget1 = CropViewWidget(self, base)
        [self.stackview.addWidget(w) for w in [widget0, widget1]]
        self.setLayout(layout)


    def change_current_view(self):
        if self.stackview.currentIndex() == 0:
            self.stackview.setCurrentIndex(1)
            pixmapi = getattr(QStyle, "SP_TitleBarShadeButton")
            self.view_button.setIcon(self.style().standardIcon(pixmapi))
        else:
            self.stackview.setCurrentIndex(0)
            pixmapi = getattr(QStyle, "SP_TitleBarUnshadeButton")
            self.view_button.setIcon(self.style().standardIcon(pixmapi))

    def update_view(self):
        self.stackview.widget(1).update_view()