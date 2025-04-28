from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QFormLayout, QTableView, QFileDialog, QMessageBox
)

from PySide6.QtCore import QSize, Qt, Slot
import os

from Config.ConfigurationConf.config import SIZE_MAX_FILE_DEFAULT, NUMBER_MAX_FILES_DEFAULT
from Models.ImportModel import ImportModel
from Utils.Create_Button import cree_button
from Utils.Load_Qss import load_qss


class ImportView(QWidget):
    def __init__(self):
        super().__init__()
        self.selected_files = None
        self._valeurs_config = (SIZE_MAX_FILE_DEFAULT, NUMBER_MAX_FILES_DEFAULT)

        self.style_sheet = load_qss("Import.qss")
        self.title_style = load_qss("Title.qss")

        self.setStyleSheet("background-color: white;")
        self.setup_ui()



    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 0, 50, 0)

        main_layout.addWidget(self.create_title("Import"))
        main_layout.addSpacing(5)
        main_layout.addWidget(self.create_subtitle("List"))
        main_layout.addSpacing(60)
        main_layout.addWidget(self.create_import_form())
        main_layout.addWidget(self.create_table())
        main_layout.addSpacing(10)

        self.setLayout(main_layout)

    def create_title(self, text):
        label = QLabel(text)
        label.setObjectName("titlestyle")
        label.setStyleSheet(self.title_style)
        return label

    def create_subtitle(self, text):
        label = QLabel(text)
        label.setObjectName("subtitlestyle")
        label.setStyleSheet(self.title_style)
        return label

    def create_import_form(self):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        container.setStyleSheet("padding-left: 0px;")

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setHorizontalSpacing(40)

        # Champ de texte sans taille fixe
        self.field = QLineEdit()
        self.field.setObjectName("line_edit_style")
        self.field.setStyleSheet(self.style_sheet)
        self.field.setMinimumHeight(26)

        label = QLabel("<b>Import Files :</b>")
        label.setTextFormat(Qt.TextFormat.RichText)
        form_layout.addRow(label, self.field)

        layout.addWidget(form_widget, stretch=8)

        # Boutons avec stretch plus petit
        import_button = cree_button("", "import.svg", 79, 28)
        import_button.setIconSize(QSize(20, 20))
        import_button.setObjectName("button_style")
        import_button.setStyleSheet(self.style_sheet)
        import_button.clicked.connect(self.affichage_popimport)

        ok_button = cree_button("OK", "", 79, 28)
        ok_button.setObjectName("button_style")
        ok_button.setStyleSheet(self.style_sheet)
        ok_button.clicked.connect(self.ImportFiles)

        layout.addWidget(import_button, stretch=1)
        layout.addWidget(ok_button, stretch=1)

        return container

    def create_table(self):
        self.table = QTableView()
        self.table.setStyleSheet(self.style_sheet)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        return self.table

    @Slot(int)
    def set_max_file_size(self, maxsize):
        self._valeurs_config = (self._valeurs_config[0], maxsize)

    @Slot(int)
    def set_max_file_count(self, maxcount):
        self._valeurs_config = (maxcount, self._valeurs_config[1])



    def affichage_popimport(self):
        fichiers, _ = QFileDialog.getOpenFileNames(self, "Choisir des fichiers à importer")
        if fichiers:
            try:
                nombre_max, taille_max_mo = self._valeurs_config
                print(self._valeurs_config)
            except ValueError:
                QMessageBox.critical(self, "Erreur", "Configuration invalide.")
                return

            fichiers_valides = []
            for f in fichiers:
                taille_mo = os.path.getsize(f) / (1024 * 1024)
                if taille_mo <= taille_max_mo:
                    fichiers_valides.append(f)
                    if len(fichiers_valides) >= nombre_max:
                        break

            if not fichiers_valides:
                QMessageBox.warning(self, "Aucun fichier accepté", "Aucun fichier ne respecte la taille permise.")
                return

            self.selected_files = fichiers_valides
            self.field.setText(", ".join(fichiers_valides))

    def ImportFiles(self):
        if self.selected_files is None:
            QMessageBox.warning(self, "Avertissement", "Veuillez sélectionner au moins un fichier.")
            return
        fichiers_valides =[]
        headers = ["File", "Name of The file"]
        #
        self.model = ImportModel([], headers)
        nombre_max, taille_max_mo = self._valeurs_config
        taille_max_mo = float(taille_max_mo)
        print(">>> valeurs config :", self._valeurs_config)
        for f in self.selected_files:
            taille_mo = os.path.getsize(f) / (1024 * 1024)
            if taille_mo <= taille_max_mo:
                fichiers_valides.append(f)
        if not fichiers_valides:
            QMessageBox.warning(self, "Aucun fichier accepté", "Aucun fichier ne respecte la taille permise.")
            return
        data = []
        for i, fichier in enumerate(fichiers_valides):
            ref = f"FIL-{i}"
            name = os.path.basename(fichier)
            data.append([ref, name])

        self.table.setModel(self.model)
        self.table.setColumnWidth(0, 70)
        self.table.setColumnWidth(1, 900)
        # self.model.beginResetModel()
        # self.model._data.clear()
        # self.model.endResetModel()

        for ref, name in data:
            row_position = self.model.rowCount()
            self.model.insertRows(row_position, 1)

            index_ref = self.model.index(row_position, 0)
            index_name = self.model.index(row_position, 1)

            self.model.setData(index_ref, ref, Qt.ItemDataRole.EditRole)
            self.model.setData(index_name, name, Qt.ItemDataRole.EditRole)

        self.selected_files = None
        self.table.setModel(self.model)

