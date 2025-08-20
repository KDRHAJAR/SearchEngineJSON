from PySide6.QtCore import Signal, Slot
from PySide6.QtGui import  Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableView, QHeaderView, QMessageBox, QSizePolicy)
from Config.FilterConf.Filter_ComboBox_Values import *
from Delegate.FilterTableDelegate import FilterTableDelegate
from Models.FilterModel import FilterModel
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.CustomProgressBar import CustomProgressBar
from Utils.Load_Qss import load_qss
from Utils.Open_Json_File import open_json_file
from Utils.Save_Data import Save_data
from Utils.Show_Message import show_message


class FilterView(QWidget):
    filters_applied = Signal(list)
    def __init__(self):
        super().__init__()

        self.progress_bar = None
        self.apply_button = None
        self.model = None
        self.table = None
        self._conv_done = None
        self._conv_total = None
        self._phase = None
        self.current_loaded_file=None
        self.stylesheet =load_qss("Filter.qss")
        self.setStyleSheet("background-color: white;")
        self.setupUi()

    def setupUi(self):
        self._phase = "idle"
        self._conv_total = 0
        self._conv_done = 0

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 0, 50, 0)
        self.setLayout(main_layout)

        main_layout.addWidget(create_title("Filter"))
        main_layout.addSpacing(5)
        main_layout.addWidget(create_subtitle("Edit your filter"))
        main_layout.addSpacing(20)

        table = self.create_table()
        main_layout.addWidget(table)
        main_layout.setStretchFactor(table, 8)

        main_layout.addSpacing(20)

        buttons = self.create_button_panel()
        main_layout.addWidget(buttons)
        main_layout.setStretchFactor(buttons, 1)

        main_layout.addSpacing(0)

        progress = self.create_progress_bar_container()
        main_layout.addWidget(progress)
        main_layout.setStretchFactor(progress, 1)

        main_layout.addStretch()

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

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        delegate = FilterTableDelegate(self.table)
        delegate.deleteRequested.connect(self.delete_row)  #je connecter mon slot a la focntion qui supprime
        self.table.setItemDelegate(delegate)

        layout.addWidget(self.table)
        return table

    def create_button_panel(self) -> QWidget:
        """
        Crée le panneau de contrôle supérieur avec :
        - bouton 'Apply' à gauche
        - boutons 'Save', 'Upload', 'Add' à droite
        """
        panel = QWidget()
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 10)  # marge basse pour séparer de la progress bar


        # Bouton "Apply" aligné à gauche
        self.apply_button = cree_button("Apply", "filterApply.svg", 118, 24)
        self.apply_button.clicked.connect(self.on_apply_clicked)

        layout.addWidget(self.apply_button)

        layout.addStretch()  # pousse les boutons suivants à droite

        # Ajouter les boutons de droite (Save, Upload, Add)
        layout.addWidget(self.create_action_buttons())

        return panel

    def create_action_buttons(self) -> QWidget:
        """
        Crée le groupe des boutons d'action à droite :
        - Save, Upload, Add
        """
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)


        save_btn = cree_button("Save", "save.svg", 118, 24)
        save_btn.clicked.connect(self.save)
        layout.addWidget(save_btn)

        upload_btn = cree_button("Upload", "upload.svg", 118, 24)
        upload_btn.clicked.connect(self.load)
        layout.addWidget(upload_btn)

        add_btn = cree_button("Add", "add.svg", 86, 23)
        add_btn.clicked.connect(self.add_filter_row)
        layout.addWidget(add_btn)

        return container

    def create_progress_bar_container(self) -> QWidget:
        """
        Crée un conteneur pour la barre de progression centrée et redimensionnable.
        """
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)


        self.progress_bar = CustomProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(15)
        self.progress_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.progress_bar.setFormat("Prêt…")  # + texte initial
        self.progress_bar.clicked.connect(self._on_progress_clicked)  # + rendre cliquable
        layout.addWidget(self.progress_bar)
        container.setFixedHeight(40)  # hauteur totale du bloc

        return container

    def delete_row(self, row):
        self.model.removeRows(row, 1)


    def add_filter_row(self):
        position = self.model.rowCount()
        self.model.insertRows(position)
        self.model.setData(self.model.index(position, 0), "And")
        self.model.setData(self.model.index(position, 2), "eq")
        self.model.setData(self.model.index(position, 4), "On")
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

            if on_off not in On_Off:
                show_message("Avertissement",
                             f"La ligne {row + 1} a un état On/Off invalide : '{on_off}'.",
                             QMessageBox.Icon.Warning)
                return

            operations_valides = Operation
            if operation not in operations_valides:
                show_message("Avertissement",
                             f"La ligne {row + 1} a une opération invalide : '{operation}'.",
                             QMessageBox.Icon.Warning)
                return

        Save_data(self, donne)

    def insert_row_into_model(self, ligne: dict):
        """permet d'insere les donne dans le model """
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


    @Slot()
    def on_apply_clicked(self):
        if self.model.rowCount() == 0:
            print("Aucun filtre défini.")
            return

        filters = []
        for row in range(self.model.rowCount()):
            filtre = {
                "lien": self.model.data(self.model.index(row, 0)),
                "nom": self.model.data(self.model.index(row, 1)),
                "operation": self.model.data(self.model.index(row, 2)),
                "valeur": self.model.data(self.model.index(row, 3)),
                "on_off": self.model.data(self.model.index(row, 4)),
            }
            if filtre["on_off"]=="On":
              filters.append(filtre)

        self.filters_applied.emit(filters)

    @Slot(list)
    def mettre_a_jour_colonnes(self, colonnes):
        self.model.set_available_columns(colonnes)


    def progress_reset(self, text="Prêt…"):
        self._phase = "idle"
        self._conv_total = 0
        self._conv_done = 0
        self.progress_bar.set_indeterminate(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat(text)

    def progress_start_conversion(self, total_files: int):
        self._phase = "conversion"
        self._conv_total = max(1, int(total_files))
        self._conv_done = 0
        self.progress_bar.set_indeterminate(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat(f"Conversion… 0/{self._conv_total}")

    def progress_tick_conversion(self):
        if self._phase != "conversion":
            return
        self._conv_done = min(self._conv_total, self._conv_done + 1)
        percent = int(self._conv_done * 100 / self._conv_total)
        self.progress_bar.setValue(percent)
        self.progress_bar.setFormat(f"Conversion… {self._conv_done}/{self._conv_total}")

    def progress_set_indeterminate(self, text="En cours…"):
        self._phase = "filtrage"
        self.progress_bar.setFormat(text)  # d'abord le texte
        self.progress_bar.set_indeterminate(True)  # ensuite indéterminé (value=-1)

    def progress_finish_success(self):
        self._phase = "visualisation"
        self.progress_bar.set_indeterminate(False)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat("Terminé 100%")

    def progress_finish_error(self, msg: str):
        self._phase = "error"
        self.progress_bar.set_indeterminate(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Erreur")
        show_message("Erreur", msg, QMessageBox.Icon.Critical)

    def _on_progress_clicked(self):
        phase_txt = {
            "idle": "En attente",
            "conversion": "Conversion JSON→NDJSON",
            "filtrage": "Filtrage Polars",
            "visualisation": "Visualisation des résultats",
            "error": "Erreur"
        }.get(self._phase, self._phase)

        extra = ""
        if self._phase == "conversion" and self._conv_total:
            extra = f"\nFichiers convertis : {self._conv_done}/{self._conv_total}"

        QMessageBox.information(self, "État du traitement", f"Phase actuelle : {phase_txt}{extra}")
