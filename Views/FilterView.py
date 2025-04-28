from PySide6.QtGui import  Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QHeaderView, QMessageBox
)
from Delegate.FilterTableDelegate import FilterTableDelegate
from Models.FilterModel import FilterModel
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.Load_Qss import load_qss
from Utils.Open_Json_File import open_json_file
from Utils.Save_Data import Save_data
from Utils.Show_Message import show_message


class FilterView(QWidget):
    def __init__(self):
        super().__init__()
        self.current_loaded_file=None
        self.stylesheet =load_qss("Filter.qss")
        self.setStyleSheet("background-color: white;")
        self.setupUi()

    def setupUi(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 0, 50, 0)
        self.setLayout(main_layout)
        main_layout.addWidget(create_title("Filter"))
        main_layout.addSpacing(5)
        main_layout.addWidget(create_subtitle("Edit your filter"))
        main_layout.addSpacing(60)

        main_layout.addSpacing(20)
        main_layout.addWidget(self.create_table())
        main_layout.addStretch(450)
        main_layout.addWidget(self.cree_buttom_controll())




    def create_table(self):
        table = QWidget()
        layout = QVBoxLayout(table)

        self.table = QTableView()

        self.table.setStyleSheet(self.stylesheet)
        self.table.verticalHeader().setVisible(False)

        # Crée un modèle vide au démarrage
        self.model = FilterModel([])
        self.table.setModel(self.model)

        self.table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        # Largeur des colonnes
        self.table.setColumnWidth(0, 120)
        self.table.setColumnWidth(1, 150)
        self.table.setColumnWidth(2, 160)
        self.table.setColumnWidth(3, 170)
        self.table.setColumnWidth(4, 120)
        self.table.setColumnWidth(5, 80)

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.table.setFixedWidth(1000)

        delegate = FilterTableDelegate(self.table)
        delegate.deleteRequested.connect(self.delete_row)  #je connecter mon slot a la focntion qui supprime
        self.table.setItemDelegate(delegate)

        layout.addWidget(self.table)
        return table


    def cree_buttom_controll(self):
        container = QWidget()
        layout =QHBoxLayout(container)
        save=cree_button("save","save.svg",118,24)
        save.clicked.connect(self.save)
        layout.addWidget(save)
        upload=cree_button("upload","upload.svg",118,24)
        upload.clicked.connect(self.load)
        layout.addWidget(upload)
        add=cree_button("add","add.svg",86,23)
        add.clicked.connect(self.add_filter_row)
        layout.addWidget(add)
        return (container)



    def delete_row(self, row):
        self.model.removeRows(row, 1)


    def add_filter_row(self):
        position = self.model.rowCount()
        self.model.insertRows(position)
        self.model.setData(self.model.index(position, 0), "And")
        self.model.setData(self.model.index(position, 2), "eq")
        self.model.setData(self.model.index(position, 4), "Off")
        self.model.setData(self.model.index(position, 5), "Delete")
    # def save(self):
    #
    #
    #     donnees = self.model.get_all_data()
    #     for row, ligne in enumerate(donnees):
    #         nom = ligne.get("nom", "")
    #         valeur = ligne.get("valeur", "")
    #         if not nom.strip() and not valeur.strip():
    #             show_message("Avertissement",
    #                          f"La ligne {row + 1} est invalide : 'Nom' ou 'Valeur' doit être rempli.",
    #                          QMessageBox.Icon.Warning)
    #             return
    #     Save_data(self,donnees)
    def save(self):
        """
        Sauvegarde les données visibles en utilisant uniquement la méthode data et le QINDEX pour extraire les données du modèle.
        """

        donne = []

        for row in range(self.model.rowCount()):
            ligne = {
                "lien": self.model.data(self.model.index(row, 0)),
                "nom": self.model.data(self.model.index(row, 1)),
                "operation": self.model.data(self.model.index(row, 2)),
                "valeur": self.model.data(self.model.index(row, 3)),
                "on_off": self.model.data(self.model.index(row, 4))
            }
            donne.append(ligne)

        for row, ligne in enumerate(donne):
            nom = ligne.get("nom", "")
            valeur = ligne.get("valeur", "")
            operation = ligne.get("operation", "")
            on_off = ligne.get("on_off", "")

            if not nom.strip() and not valeur.strip():
                show_message("Avertissement",
                             f"La ligne {row + 1} est invalide : nom ou valeur doit être rempli.",
                             QMessageBox.Icon.Warning)
                return

            if on_off not in ("On", "Off"):
                show_message("Avertissement",
                             f"La ligne {row + 1} a un état On/Off invalide : '{on_off}'.",
                             QMessageBox.Icon.Warning)
                return

            operations_valides = ["Equal", "Not Equal", "Greater Than", "Less Than", "Contains", "Starts With",
                                  "Ends With"]
            if operation not in operations_valides:
                show_message("Avertissement",
                             f"La ligne {row + 1} a une opération invalide : '{operation}'.",
                             QMessageBox.Icon.Warning)
                return

        Save_data(self, donne)

    def insert_row_into_model(self, ligne: dict):
        row_position = self.model.rowCount()
        self.model.insertRows(row_position)
        self.model.setData(self.model.index(row_position, 0), ligne.get("lien", ""))
        self.model.setData(self.model.index(row_position, 1), ligne.get("nom", ""))
        self.model.setData(self.model.index(row_position, 2), ligne.get("operation", ""))
        self.model.setData(self.model.index(row_position, 3), ligne.get("valeur", ""))
        self.model.setData(self.model.index(row_position, 4), ligne.get("on_off", ""))



    def load(self):
        contenu, fichier = open_json_file(self,"Filtre")
        if contenu is None:
            return
        self.current_loaded_file = fichier
        self.model.clear()
        for ligne in contenu:
            self.insert_row_into_model(ligne)


