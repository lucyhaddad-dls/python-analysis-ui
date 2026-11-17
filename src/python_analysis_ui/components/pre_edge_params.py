from PySide6.QtWidgets import (QWidget, QLabel, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QStyle)
from .CheckableComboBox import CheckableComboBox
from python_analysis_ui.utils.data import DataHolder
from .pre_edge_plot import PreEdgePlot
from PySide6.QtCore import Qt

class PreEdgeView(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.data_holder = data_holder

        layout = QHBoxLayout()
        self.setLayout(layout)
        layout_01 = QHBoxLayout()
        layout.addLayout(layout_01)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Pre edge order"))
        pre_combo = CheckableComboBox(mode="Radio")
        pre_combo.addItems(["0", "1", "2", "3"])
        pre_combo.setCurrentIndex(1)
        pre_combo.model().item(1).setCheckState(Qt.CheckState.Checked)
        
        pre_combo.currentIndexChanged.connect(self.on_param_change)
        hlayout.addWidget(pre_combo)
        layout.addLayout(hlayout)

        hlayout = QHBoxLayout()
        hlayout.addWidget(QLabel("Post-edge order"))
        post_combo = CheckableComboBox(mode="Radio")
        post_combo.addItems(["0", "1", "2", "3"])
        post_combo.setCurrentIndex(2)
        post_combo.model().item(2).setCheckState(Qt.CheckState.Checked)
        post_combo.currentIndexChanged.connect(self.on_param_change)
        hlayout.addWidget(post_combo)
        layout.addLayout(hlayout)
        self.params = [pre_combo, post_combo]

        self.run_button = QPushButton("Run")
        self.refresh_view()
        layout.addWidget(self.run_button)
        self.run_button.clicked.connect(self.run_pre_edge)

    def on_param_change(self):
        pre_param = self.params[0].getCheckedItems()
        post_param = self.params[1].getCheckedItems()

        if len(pre_param) >= 1:
            pre_param = int(pre_param[0].text())
        else:
            pre_param = None
        if len(post_param) >=1:
            post_param = int(post_param[0].text())
        else:
            post_param = None
        return pre_param, post_param

    def run_pre_edge(self):
        pre, post = self.on_param_change()
        self.win = PreEdgePlot(data_holder=self.data_holder, parent=self,
                               pre_order=pre, post_order=post)
        self.win.show()

    def refresh_view(self):
        if hasattr(self.data_holder, "data") and self.data_holder.data is not None:
            self.run_button.setDisabled(False)
        else:
            self.run_button.setDisabled(True)


class EmptyView(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QHBoxLayout()
        self.setLayout(layout)
    

class PreEdgeParams(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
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

        widget_0 = EmptyView(self)
        widget_1 = PreEdgeView(data_holder, self)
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

    def refresh_view(self):
        self.stackview.widget(1).refresh_view()