from PySide6.QtWidgets import (
    QWidget, QLabel, QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem,
    QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QSizePolicy
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, Signal
import os

from Config.CheminIcons import image_path
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.Load_Qss import load_qss
from Views.SchemaViewer import SchemaViewer


class Card(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("card")
        self.setStyleSheet("background-color: white;")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFrameShadow(QFrame.Shadow.Raised)


class StatisticsView(QWidget):
    signal_afficher_schema = Signal(list)
    def __init__(self):
        super().__init__()
        self.setStyleSheet(load_qss("Statistics.qss"))

        self.number_of_files_label = None
        self.number_of_columns_label = None
        self.schemas = []
        self.setUpUi()

    def setUpUi(self):
        layout = QGridLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        #  Sidebar à gauche - Colonne 0
        self.rightpart = self.create_sidebar_widget()
        self.rightpart.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.rightpart, 0, 0)

        # 🟨 Contenu principal à droite - Colonne 1
        self.right_container = self.create_right_container()
        self.right_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.right_container, 0, 1)


        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 4)

    def create_sidebar_widget(self):
        sidebar = QWidget()
        sidebar.setFixedWidth(270)  # Réduit la largeur de la colonne de gauche
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        layout.addWidget(self.create_title_card())
        layout.addWidget(self.create_schema_card())
        layout.addWidget(self.create_null_column_card())

        return sidebar

    def create_right_container(self):
        container = QWidget()
        layout = QGridLayout(container)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        self.number_of_files_label = QLabel("0")
        self.number_of_columns_label = QLabel("0")
        # Ligne 0 : Cartes info
        layout.addWidget(self.create_info_card("Number Of files",  self.number_of_files_label, "infofiles.png", 30), 0, 0)
        layout.addWidget(self.create_info_card("Number Of Lines", "0", "lineinfo.png", 30), 0, 1)
        layout.addWidget(self.create_info_card("Number Of Columns", self.number_of_columns_label, None, 0), 0, 2)
        layout.addWidget(self.create_info_card("Another Info", "XXX", None, 0), 0, 3)

        # Ligne 1 : Table
        layout.addWidget(self.create_table_card(), 1, 0, 1, 4)

        # Ligne 2 : Bas
        layout.addWidget(self.create_analysis_card(), 2, 0, 1, 2)
        layout.addWidget(self.create_duplicates_card(), 2, 2, 1, 2)

        return container

    def create_title_card(self):
        card = Card()
        layout = QVBoxLayout(card)
        layout.setSpacing(5)

        layout.addWidget(create_title("Statistics"))
        layout.addWidget(create_subtitle("Analyse"))

        pixmap = QPixmap(os.path.join(image_path, "Statistiqueimage.png")).scaled(
            75, 75, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        image_label = QLabel()
        image_label.setPixmap(pixmap)
        image_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(image_label)

        return card

    def create_schema_card(self):
        card = Card()
        layout = QVBoxLayout(card)
        layout.setSpacing(8)
        layout.addWidget(QLabel("Les schémas des fichiers"))
        bouton = cree_button("Visualiser le schéma", "loop.svg", 150, 20)
        bouton.clicked.connect(self.ouvrir_schema_viewer)
        layout.addWidget(bouton)
        return card

    def create_null_column_card(self):
        card = Card()
        layout = QVBoxLayout(card)
        layout.setSpacing(8)

        layout.addWidget(QLabel("Colonne nulle"))
        labelpercent = QLabel("56 %")
        labelpercent.setObjectName("percent_label")
        layout.addWidget(labelpercent)

        list_null = QListWidget()

        for _ in range(5):
            QListWidgetItem("Colonne 1", list_null)
        layout.addWidget(list_null)

        layout.addWidget(cree_button("Table des colonnes", "display.svg", 160, 25))
        return card

    def create_info_card(self, title: str, value, image: str, taille: int):
        card = Card()
        card.setObjectName("card")
        card.setFixedHeight(100)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(5)
        card_layout.setContentsMargins(10, 10, 10, 10)

        # Titre
        title_label = QLabel(title)
        title_label.setStyleSheet("color: grey; font-size: 13px;")
        card_layout.addWidget(title_label)

        # Si value est une chaîne, on le transforme en QLabel
        if isinstance(value, str):
            value_label = QLabel(value)
        else:
            value_label = value  # QLabel déjà fourni

        value_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        card_layout.addWidget(value_label)

        # Ajout de l'image si elle existe
        if image:
            pixmap = QPixmap(os.path.join(image_path, image)).scaled(
                taille, taille, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            image_label = QLabel()
            image_label.setPixmap(pixmap)

            icon_layout = QHBoxLayout()
            icon_layout.addStretch()
            icon_layout.addWidget(image_label)
            card_layout.addLayout(icon_layout)

        return card

    def create_table_card(self):
        table = QTableWidget(10, 5)
        table.setHorizontalHeaderLabels(["Line", "COL 1", "COL2", "COL3", "COL4"])
        for i in range(4):
            for j in range(4):
                table.setItem(i, j, QTableWidgetItem(f"Value {i+1}-{j+1}"))
        table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return table

    def create_analysis_card(self):
        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.addWidget(QLabel("Analyse lignes"))
        percent = QLabel("56 %")
        percent.setObjectName("percent_label")
        layout.addWidget(percent)
        layout.addWidget(cree_button("Voir les lignes", "line.svg", 140, 20))
        return card

    def create_duplicates_card(self):
        card = Card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.addWidget(QLabel("Colonnes en double"))
        label = QLabel("22% - 3 détectées")
        label.setObjectName("percent_label")
        layout.addWidget(label)
        layout.addWidget(cree_button("Voir les doublons", "duplica.svg", 140, 20))
        return card

    def get_number_of_files(self, file_list: list):
        """Met à jour dynamiquement le nombre de fichiers dans la carte"""
        if self.number_of_files_label:
            self.number_of_files_label.setText(str(len(file_list)))

    def get_number_of_Columns(self, column_list: list):
        """Met à jour dynamiquement le nombre de colonnes dans la carte"""
        if self.number_of_columns_label:
            self.number_of_columns_label.setText(str(len(set(column_list))))

    def recevoir_schemas(self, schemas: list):
        self.schemas = schemas

    def ouvrir_schema_viewer(self):
        self.signal_afficher_schema.emit(self.schemas)

