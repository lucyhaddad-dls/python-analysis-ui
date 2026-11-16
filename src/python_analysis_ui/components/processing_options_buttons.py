from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout, 
                               QPushButton,)

class ProcessingOptions(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addWidget(QLabel("Processing Options"))

        hlayout = QHBoxLayout()
        label = QLabel("Normalisation/Pre-edge")
        norm_button = QPushButton("Run")
        norm_button.setDisabled(True)
        [hlayout.addWidget(w) for w in [label, norm_button]]
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        label = QLabel("Crop Dataset")
        crop_button = QPushButton("Run")
        crop_button.setDisabled(True)
        [hlayout.addWidget(w) for w in [label, crop_button]]
        layout.addLayout(hlayout)

        self.all_buttons = [norm_button, crop_button]

    def refresh_view(self):
        data_holder = self.parent.data_holder
        if hasattr(data_holder, "data"):
            [button.setDisabled(False) for button in self.all_buttons]
        else:
            [button.setDisabled(True) for button in self.all_buttons]