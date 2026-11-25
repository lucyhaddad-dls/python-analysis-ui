from PySide6.QtWidgets import QWidget, QHBoxLayout

class EmptyWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QHBoxLayout()
        self.setLayout(layout)