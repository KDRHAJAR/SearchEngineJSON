import os

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QFrame, QStackedWidget, QMessageBox
)

from Utils.Show_Message import show_message
from Utils.array_json_vers_ndjson import array_json_vers_ndjson
from Utils.rechercher_dans_plusieurs_fichiers import rechercher_dans_plusieurs_fichiers
from Views.ComposantFermer import ComposantFermer
from Views.ConfigurationView import ConfigurationView
from Views.FilterView import FilterView
from Views.ImportView import ImportView
from Views.SidebarView import SideBarView
from Views.StatisticsView import StatisticsView
from Views.VisualisationView import VisualisationView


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

    def setup_sidebar(self, layout):  #fonction qui permet d'ajouter un qwidget à un layout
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
        self.visualisation_view = VisualisationView()
        self.statistic_view=StatisticsView()

        self.stacked_widget.addWidget(self.import_view)
        self.stacked_widget.addWidget(self.config_view)
        self.stacked_widget.addWidget(self.filterview)
        self.stacked_widget.addWidget(self.visualisation_view)
        self.stacked_widget.addWidget(self.statistic_view)

        layout.addWidget(self.stacked_widget)

    def connect_signals(self): #j'affect a chaque bouton son signal
        # cnfigurationView emet des valeurs pour importView
        self.config_view.configSizeSignal.connect(self.import_view.set_max_file_size)
        self.config_view.configNumberSignal.connect(self.import_view.set_max_file_count)
        self.filterview.filters_applied.connect(self.appliquer_filtre_aux_fichiers)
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
        self.menu.VisualizationButton.clicked.connect(
            lambda: self.stacked_widget.setCurrentWidget(self.visualisation_view)
        )
        self.menu.StatisticsButton.clicked.connect(
            lambda : self.stacked_widget.setCurrentWidget(self.statistic_view)
        )
        self.import_view.fichiers_importes.connect(self.filterview.mettre_a_jour_colonnes)


    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPos()


    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.pos() + delta)
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None

    @Slot(list)
    def appliquer_filtre_aux_fichiers(self, filtres):
        fichiers = self.import_view.selected_files

        if not fichiers:
            show_message("Fichiers manquants", "Veuillez importer des fichiers avant d'appliquer un filtre.",
                         parent=self)
            return

        fichiers_json = [f for f in fichiers if f.endswith(".json")]
        fichiers_ndjson_existent = [f for f in fichiers_json if os.path.isfile(f.replace(".json", ".ndjson"))]
        fichiers_ndjson_absents = [f for f in fichiers_json if not os.path.isfile(f.replace(".json", ".ndjson"))]

        reconvertir = False
        if fichiers_ndjson_existent:
            reponse = QMessageBox.question(
                self,
                "NDJSON déjà existants",
                f"{len(fichiers_ndjson_existent)} fichier(s) NDJSON existent déjà.\n"
                f"Voulez-vous les reconvertir ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            reconvertir = reponse == QMessageBox.StandardButton.Yes


        fichiers_a_convertir = fichiers_ndjson_absents + (fichiers_ndjson_existent if reconvertir else [])
        for f in fichiers_a_convertir:
            array_json_vers_ndjson(f)

        try:
            result = rechercher_dans_plusieurs_fichiers(fichiers, filtres)
            df = result.collect()

            self.visualisation_view.afficher_resultat(df)
            self.stacked_widget.setCurrentWidget(self.visualisation_view)

        except Exception as e:
            show_message("Erreur de filtrage", str(e), icon=QMessageBox.Icon.Critical, parent=self)
