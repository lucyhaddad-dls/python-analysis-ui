
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, 
                               QComboBox, QPushButton, QLabel,
                               QStackedWidget, QStyle, )
from python_analysis_ui.utils.data import DataHolder
from .empty_widget import EmptyWidget

class CropViewWidget(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.data_holder = data_holder

        layout = QHBoxLayout()
        self.setLayout(layout)
        combo = QComboBox()
        combo.addItems(["Crop to Energy Values", "Crop by Plot"])
        layout.addWidget(combo)
        self.button = QPushButton("Crop")
        self.button.setDisabled(True)
        layout.addWidget(self.button)

    def refresh_view(self):
        if hasattr(self.data_holder, "data") and self.data_holder.data is not None:
            self.button.setDisabled(False)
        else:
            self.button.setDisabled(True)

class CropView(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.data_holder = data_holder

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
        widget1 = CropViewWidget(self.data_holder, self)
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

    def refresh_view(self):
        self.stackview.widget(1).refresh_view()