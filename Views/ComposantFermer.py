from PySide6.QtWidgets import  QHBoxLayout, QWidget
from PySide6.QtCore import QSize
from Utils.Create_Button import cree_button
from Utils.Load_Qss import load_qss


class ComposantFermer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.style_sheet = load_qss("ComposantFermer.qss") #Static Function look on directory utils
        self.setStyleSheet(self.style_sheet)
        self.setup_ui()



    def setup_ui(self):
        layout = QHBoxLayout()
        self.setLayout(layout)
        self.reduce_button=cree_button("","reduce.svg",32,32)
        self.reduce_button.setObjectName("normalButton")
        self.reduce_button.setIconSize(QSize(24,24))


        self.maximize_button = cree_button("","bigger.svg",32,32)
        self.maximize_button.setObjectName("normalButton")
        self.maximize_button.setIconSize(QSize(24, 24))

        self.close_button=cree_button("","fermer.svg",32,32)
        self.close_button.setIconSize(QSize(24,24))
        self.close_button.setObjectName("closeButton")


        layout.addWidget(self.reduce_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(self.close_button)

        self.connect_signals()



    def connect_signals(self):
        if self.parent:
            self.close_button.clicked.connect(self.parent.close)
            self.maximize_button.clicked.connect(self.parent.toggle_maximize)
            self.reduce_button.clicked.connect(self.parent.showMinimized)
