from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QStyle, QComboBox)

from python_analysis_ui.utils.data import DataHolder, ProcDataHolder
from python_analysis_ui.components.plotting.pre_edge_plot import PreEdgeWidget
from ..empty_widget import EmptyWidget

class PreEdgeView(QWidget):
    def __init__(self, data_holder:DataHolder, proc_data:ProcDataHolder, parent=None):
        super().__init__()
        self.data_holder = data_holder

        layout = QHBoxLayout()
        self.setLayout(layout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Pre edge order"))
        pre_combo = QComboBox()
        pre_combo.addItems(["0", "1", "2", "3"])
        pre_combo.setCurrentIndex(1)
        
        pre_combo.currentIndexChanged.connect(self.on_param_change)
        hlayout.addWidget(pre_combo)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Post-edge order"))
        post_combo = QComboBox()
        post_combo.addItems(["0", "1", "2", "3"])
        post_combo.setCurrentIndex(2)
        post_combo.currentIndexChanged.connect(self.on_param_change)
        hlayout.addWidget(post_combo)
        layout.addLayout(hlayout)
        self.params = [pre_combo, post_combo]

        self.run_button = QPushButton("Run")
        self.update_view()
        layout.addWidget(self.run_button)
        self.run_button.clicked.connect(self.run_pre_edge)

    def on_param_change(self):
        pre_param = int(self.params[0].currentText())
        post_param = int(self.params[1].currentText())

        return pre_param, post_param

    def run_pre_edge(self):
        pre, post = self.on_param_change()
        self.win = PreEdgeWidget(data_holder=self.data_holder, parent=self,
                               pre_order=pre, post_order=post)
        self.win.show()

    def update_view(self):
        if hasattr(self.data_holder, "data") and self.data_holder.data is not None:
            self.run_button.setDisabled(False)
        else:
            self.run_button.setDisabled(True)
    

class PreEdgeParams(QWidget):
    def __init__(self, data_holder:DataHolder, proc_data:ProcDataHolder, parent=None):
        super().__init__()
        self.parent = parent

        self.stackview = QStackedWidget(self)
        layout = QVBoxLayout()
        
        layout_00 = QHBoxLayout()
        layout_00.addWidget(QLabel("Pre Edge/Normalisation"))
        pixmapi = getattr(QStyle, "SP_TitleBarUnshadeButton")
        self.view_button = QPushButton( icon=self.style().standardIcon(pixmapi),
        flat=True)
        self.view_button.clicked.connect(self.change_current_view)
        layout_00.addWidget(self.view_button)
        layout.addLayout(layout_00)
        layout.addWidget(self.stackview)

        widget_0 = EmptyWidget(self)
        widget_1 = PreEdgeView(data_holder, proc_data, self)
        self.stackview.addWidget(widget_0)
        self.stackview.addWidget(widget_1)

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