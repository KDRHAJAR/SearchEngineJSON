from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QFrame, QStackedWidget
)

from Views.ComposantFermer import ComposantFermer
from Views.ConfigurationView import ConfigurationView
from Views.FilterView import FilterView
from Views.ImportView import ImportView
from Views.SidebarView import SideBarView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.old_pos = None
        geometry=self.screen().availableGeometry()
        self.screen().availableGeometry()
        self.setFixedSize(int(geometry.width() * 0.9),
                          int(geometry.height() * 0.95))  # dimension basée sur la taille de l'écran

        self.setWindowFlags(Qt.FramelessWindowHint)

        self.init_ui() #cette focntion qui contruit l'architecture de la page

    def init_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.central_widget.setStyleSheet("background-color: white;")

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.central_widget.setLayout(main_layout)

        # la fermeture
        self.closetab = ComposantFermer(self)
        self.closetab.setFixedWidth(150)
        main_layout.addWidget(self.closetab, alignment=Qt.AlignmentFlag.AlignRight)

        # Partie inférieure qui est [menu + contenu]
        down_layout = QHBoxLayout()
        main_layout.addLayout(down_layout)

        self.setup_sidebar(down_layout)
        self.setup_separator(down_layout)
        self.setup_views(down_layout)
        self.connect_signals()

    def setup_sidebar(self, layout):  #focntion qui permet d'ajouter un qwidget à un layout
        self.menu = SideBarView()
        layout.addWidget(self.menu)

    def setup_separator(self, layout): #le qwidget est separateur ici
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet("background-color: #d0d0d0;")
        separator.setFixedWidth(1)
        layout.addWidget(separator)

    def setup_views(self, layout):
        self.stacked_widget = QStackedWidget()
        self.import_view = ImportView()
        self.config_view = ConfigurationView()
        self.filterview = FilterView()

        self.stacked_widget.addWidget(self.import_view)  # Index 0
        self.stacked_widget.addWidget(self.config_view)  # Index 1
        self.stacked_widget.addWidget(self.filterview)

        layout.addWidget(self.stacked_widget)

    def connect_signals(self): #j'affect a chaque bouton son signal
        # cnfigurationView emet des valeurs pour importView
        self.config_view.configSizeSignal.connect(self.import_view.set_max_file_size)
        self.config_view.configNumberSignal.connect(self.import_view.set_max_file_count)

        # la navigation dnas  le sidebar
        self.menu.ImportButton.clicked.connect(
            lambda: self.stacked_widget.setCurrentWidget(self.import_view)
        )
        self.menu.ConfigurationButton.clicked.connect(
            lambda: self.stacked_widget.setCurrentWidget(self.config_view)
        )
        self.menu.FiltresButton.clicked.connect(
            lambda: self.stacked_widget.setCurrentWidget(self.filterview)
        )
    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.pos() + delta)
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None
