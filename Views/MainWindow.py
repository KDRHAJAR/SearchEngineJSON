import os
import sys
import time

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QFrame,
    QStackedWidget,  QSizePolicy
)

from Utils.Show_Message import show_message

from Utils.moteur_filtrage import *
from Views.SchemaViewer import SchemaViewer
from Views.SidebarView import SideBarView
from Views.ImportView import ImportView
from Views.ConfigurationView import ConfigurationView
from Views.FilterView import FilterView
from Views.VisualisationView import VisualisationView
from Views.StatisticsView import StatisticsView
from Views.ComposantFermer import ComposantFermer

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.old_pos = None
        geometry = self.screen().availableGeometry()
        self.setFixedSize(int(geometry.width() * 0.9), int(geometry.height() * 0.95))
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)

        self.init_ui()

    def init_ui(self):
        sidebar_widget = self.create_sidebar_widget()
        self.main_layout.addWidget(sidebar_widget)




        central_widget = self.create_central_widget()
        self.main_layout.addWidget(central_widget)

        self.connect_signals()

    def create_sidebar_widget(self):
        sidebar_widget = QWidget()
        sidebar_widget.setStyleSheet("background-color: white;")


        screen_width = self.screen().availableGeometry().width()
        sidebar_width = int(screen_width * 0.19)  #  19% de la largeur

        sidebar_widget.setFixedWidth(sidebar_width)

        sidebar_layout = QVBoxLayout(sidebar_widget)
        self.menu = SideBarView()
        sidebar_layout.addWidget(self.menu)

        return sidebar_widget

    def create_central_widget(self):
        self.right_container = QWidget()

        self.right_layout = QVBoxLayout(self.right_container)
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(0)



        # Composant de fermeture en haut à droite
        self.closetab = ComposantFermer(self)
        self.closetab.setFixedWidth(150)

        self.right_layout.addWidget(self.closetab, alignment=Qt.AlignmentFlag.AlignRight)
        self.right_container.setStyleSheet("background-color: white;")
        # Zone centrale
        self.stacked_widget = QStackedWidget()

        self.stacked_widget.setContentsMargins(0, 0, 0, 0)  # Supprime marges internes si défini
        self.stacked_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Ajout des vues
        self.import_view = ImportView()
        self.config_view = ConfigurationView()
        self.filterview = FilterView()
        self.visualisation_view = VisualisationView()
        self.statistic_view = StatisticsView()
        self.schema_viewer = SchemaViewer([])

        self.stacked_widget.addWidget(self.config_view)
        self.stacked_widget.addWidget(self.import_view)
        self.stacked_widget.addWidget(self.filterview)
        self.stacked_widget.addWidget(self.visualisation_view)
        self.stacked_widget.addWidget(self.statistic_view)
        self.stacked_widget.addWidget(self.schema_viewer)

        self.right_layout.addWidget(self.stacked_widget)

        return self.right_container

    def connect_signals(self):
        self.config_view.configSizeSignal.connect(self.import_view.set_max_file_size)
        self.config_view.configNumberSignal.connect(self.import_view.set_max_file_count)
        self.filterview.filters_applied.connect(self.appliquer_filtre_aux_fichiers)

        self.menu.ImportButton.clicked.connect(lambda: self.switch_view(self.import_view,grey=True))
        self.menu.ConfigurationButton.clicked.connect(lambda: self.switch_view(self.config_view))
        self.menu.FiltresButton.clicked.connect(lambda: self.switch_view(self.filterview))
        self.menu.VisualizationButton.clicked.connect(lambda: self.switch_view(self.visualisation_view))
        self.menu.StatisticsButton.clicked.connect(lambda: self.switch_view(self.statistic_view, grey=True))


        self.import_view.fichiers_importes.connect(self.filterview.mettre_a_jour_colonnes)

        self.import_view.fichiers_importes.connect(self.statistic_view.get_number_of_Columns)
        self.import_view.fichiers_importes.connect(self.statistic_view.recevoir_schemas)

        self.import_view.file_ndjson_signal.connect(self.statistic_view.update_null_column_card)
        self.import_view.files_name_signal.connect(self.statistic_view.get_number_of_files)



        self.import_view.files_name_signal.connect(self.statistic_view.size_imported)
        self.import_view.apercu_dataframe.connect(self.statistic_view.afficher_apercu)

    @Slot(list)
    def appliquer_filtre_aux_fichiers(self, filtres):
        fichiers = self.import_view.selected_files

        if not fichiers:
            show_message("Fichiers manquants", "Veuillez importer des fichiers avant d'appliquer un filtre.",
                         parent=self)
            return


        start_time = time.time()
        df = moteur_filtrage(fichiers, filtres)
        print(f"⏱️ Temps total de moteur filtrage sans affichage : {time.time() - start_time:.3f} s")
        self.visualisation_view.afficher_resultat(df)
        self.stacked_widget.setCurrentWidget(self.visualisation_view)
        print(f"⏱️ Temps total : {time.time() - start_time:.3f} s")

    def switch_view(self, widget, grey=False):
        self.stacked_widget.setCurrentWidget(widget)
        color = "#f2f2f2" if grey else "white"
        self.right_container.setStyleSheet(f"background-color: {color};")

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



