import sys, os
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem, QFrame, QSizePolicy
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt
from Config.CheminIcons import image_path
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.Load_Qss import load_qss


class Card(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("card")
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)


class StatisticsView(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet(load_qss("Statistics.qss"))
        self.setUpUi()

    def setUpUi(self):
        main_layout = QHBoxLayout(self)
        self.setObjectName("main")
        main_layout.addWidget(self.create_right_cards(), 1)
        main_layout.addWidget(self.create_left_cards(), 3)

    def create_right_cards(self):
        right_card = QWidget()
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(0, 0, 10, 0)
        right_layout.setSpacing(10)

        right_layout.addWidget(self.create_title_card())
        right_layout.addWidget(self.create_schema_card())
        right_layout.addWidget(self.create_null_column_card())

        return right_card

    def create_left_cards(self):
        left_card = QWidget()
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)

        left_layout.addWidget(self.create_info_cards_section())
        left_layout.addWidget(self.create_table_card())
        left_layout.addWidget(self.create_bottom_cards())

        return left_card

    def create_title_card(self):
        card = Card()
        layout = QVBoxLayout(card)
        layout.setSpacing(5)

        layout.addWidget(create_title("Statistics"))
        layout.addWidget(create_subtitle("Analyse"))

        pixmap = QPixmap(os.path.join(image_path, "Statistiqueimage.png")).scaled(
            80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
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
        layout.addWidget(cree_button("Visualiser le schéma", "loop.svg", 250, 30))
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
        for _ in range(10):
            QListWidgetItem("Colonne 1", list_null)
        layout.addWidget(list_null)

        layout.addWidget(cree_button("Afficher les colonnes nulles", "display.svg", 250, 30))
        return card

    def create_info_cards_section(self):
        container = QWidget()
        layout = QHBoxLayout()
        layout.setSpacing(15)
        layout.addWidget(self.create_info_card("Number Of files", "100", "infofiles.png",50))
        layout.addWidget(self.create_info_card("Number Of Lines", "100", "lineinfo.png",40))
        layout.addWidget(self.create_info_card("Another Info", "XXX", None,0))
        layout.addWidget(self.create_info_card("Another Info", "XXX", None,0))

        container.setLayout(layout)
        return container

    def create_info_card(self, text, pourcentage, image, taille):
        card = Card()
        card.setFixedWidth(193)
        card.setObjectName("card")
        card.setFixedHeight(110)
        card.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(5)
        card_layout.setContentsMargins(10, 10, 10, 10)

        # Texte en haut
        title_label = QLabel(text)
        title_label.setStyleSheet("color: grey; font-size: 13px;")
        pourcentage_label = QLabel(pourcentage)
        pourcentage_label.setStyleSheet("font-weight: bold; font-size: 14px;")

        card_layout.addWidget(title_label)
        card_layout.addWidget(pourcentage_label)

        # Icône en bas à droite dans une ligne horizontale
        if image:
            pixmap = QPixmap(os.path.join(image_path, image)).scaled(taille, taille, Qt.KeepAspectRatio,
                                                                     Qt.SmoothTransformation)
            icon_label = QLabel()
            icon_label.setPixmap(pixmap)

            icon_layout = QHBoxLayout()
            icon_layout.addStretch()
            icon_layout.addWidget(icon_label)
            card_layout.addLayout(icon_layout)

        return card

    def create_table_card(self):
        table = QTableWidget(10, 6)
        table.setHorizontalHeaderLabels(["Line", "COL 1", "COL2", "COL3", "COL4", "COL5"])
        for i in range(10):
            table.setItem(i, 0, QTableWidgetItem("1"))
            table.setItem(i, 1, QTableWidgetItem("Task 1"))
            for j in range(2, 6):
                table.setItem(i, j, QTableWidgetItem("Value1"))
        table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        return table

    def create_bottom_cards(self):
        box = QWidget()
        layout = QHBoxLayout(box)
        layout.setSpacing(15)

        analyse_card = Card()
        analyse_layout = QVBoxLayout(analyse_card)
        analyse_layout.setSpacing(5)
        analyse_layout.setContentsMargins(10, 10, 10, 10)
        analyse_layout.addWidget(QLabel("Analyse lignes"))
        labelpercent = QLabel("56 %")
        labelpercent.setObjectName("percent_label")
        analyse_layout.addWidget(labelpercent)
        analyse_layout.addWidget(cree_button("Voir les lignes", "line.svg", 140, 20))

        double_card = Card()
        double_layout = QVBoxLayout(double_card)
        double_layout.setSpacing(5)
        double_layout.setContentsMargins(10, 10, 10, 10)
        double_layout.addWidget(QLabel("Colonnes en double"))
        labelcolonnedouble = QLabel("22% - 3 détectées")
        labelcolonnedouble.setObjectName("percent_label")
        double_layout.addWidget(labelcolonnedouble)
        double_layout.addWidget(cree_button("Voir les doublons", "duplica.svg", 140, 20))

        layout.addWidget(analyse_card)
        layout.addWidget(double_card)

        return box



