from PySide6.QtWidgets import (QWidget,QHBoxLayout, QVBoxLayout, QLabel)
from .stack_data_dialog import StackPopUp
from .read_more_data_dialog import FileReadDialog            

class FileInfoPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        main_layout = QHBoxLayout()

        tmp_label = QLabel("File View Panel (placeholder)")
        test_layout = QVBoxLayout()
        test_layout.addWidget(tmp_label)
        main_layout.addLayout(test_layout)
        
        self.setLayout(main_layout)

    def on_read_data(self):
        # show a pop up viewer.
        self.parent.data_holder.check_xy_data()
        if self.parent.data_holder.status == "stack":
            self.pop_up = StackPopUp(self.parent.data_holder, self)
            self.pop_up.show()
            
        elif self.parent.data_holder.status == "add":
            path = self.parent.data_holder.data.meta.path
            self.pop_up = FileReadDialog(path, self.parent.data_holder, self)
            self.pop_up.show()

        elif self.parent.data_holder.status == "ready":
            print("data ready ")
 