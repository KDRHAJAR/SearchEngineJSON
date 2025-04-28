from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QFormLayout, QMessageBox
)
from PySide6.QtGui import QIntValidator
from PySide6.QtCore import QSize, Qt, Signal
import os

from Config.ConfigurationConf.config import *
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.Load_Qss import load_qss
from Utils.Open_Json_File import open_json_file
from Utils.Save_Data import Save_data
from Utils.Show_Message import show_message


class ConfigurationView(QWidget):


    configNumberSignal = Signal(int)
    configSizeSignal = Signal(int)

    def __init__(self):
        super().__init__()


        self.style_sheet = load_qss("Configuration.qss")
        self.title_style = load_qss("Title.qss")

        self.init_ui()



    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 50, 0)

        layout.addWidget(create_title("Configuration"))
        layout.addWidget(create_subtitle("Configure your App"))
        layout.addSpacing(136)
        layout.addLayout(self.create_form())
        layout.addSpacing(30)
        layout.addLayout(self.create_buttons())
        layout.addStretch(20)

        self.setLayout(layout)





    def create_form(self):
        form_layout = QFormLayout()
        form_layout.setHorizontalSpacing(146)
        form_layout.setVerticalSpacing(20)

        self.size_max_file = QLineEdit(str(SIZE_MAX_FILE_DEFAULT))
        self.number_max_files = QLineEdit(str(NUMBER_MAX_FILES_DEFAULT))

        self.size_max_file.setValidator(QIntValidator(1, SIZE_MAX_FILE_LIMIT, self))
        self.number_max_files.setValidator(QIntValidator(1, NUMBER_MAX_FILES_LIMIT, self))

        self.size_max_file.setObjectName("line_edit_style")
        self.number_max_files.setObjectName("line_edit_style")
        self.size_max_file.setStyleSheet(self.style_sheet)
        self.number_max_files.setStyleSheet(self.style_sheet)

        # Signal envoyé dès qu'on modifie un champ
        self.size_max_file.textEdited.connect(self.emettre_config)
        self.number_max_files.textEdited.connect(self.emettre_config)

        label_size = QLabel(f"<b>Size Maximum of a file</b><br><small>Maximum {SIZE_MAX_FILE_LIMIT} MB</small>")
        label_size.setTextFormat(Qt.TextFormat.RichText)

        label_number = QLabel(f"<b>Number Maximum Of files</b><br><small>Maximum {NUMBER_MAX_FILES_LIMIT}</small>")
        label_number.setTextFormat(Qt.TextFormat.RichText)

        form_layout.addRow(label_size, self.size_max_file)
        form_layout.addRow(label_number, self.number_max_files)


        return form_layout

    def create_buttons(self):
        layout = QHBoxLayout()
        upload=cree_button("Upload","upload.svg",151,25)
        upload.setObjectName("button_style")
        upload.setStyleSheet(self.style_sheet)
        upload.setIconSize(QSize(20, 20))
        upload.clicked.connect(self.upload_file)
        save = cree_button("save","save.svg",151,25)
        save.setObjectName("button_style")
        save.setStyleSheet(self.style_sheet)
        save.setIconSize(QSize(20, 20))
        save.clicked.connect(self.save_config)

        layout.addStretch()
        layout.addWidget(upload)
        layout.addSpacing(10)
        layout.addWidget(save)
        layout.addStretch()

        return layout

    def emettre_config(self):
        """
        Émet le signal contenant les valeurs de configuration saisies par l'utilisateur.

        Si les champs sont vides, non numériques ou hors des limites autorisées,
        un message d'erreur est affiché et le signal n'est pas émis.
        """

        size_text = self.size_max_file.text()
        number_text = self.number_max_files.text()


        #utiliser les validator (taille je l'ai oublié)


        # Vérifier que les champs ne sont pas vides

        try:
            size = int(size_text) if size_text else SIZE_MAX_FILE_DEFAULT
            number = int(number_text) if number_text else NUMBER_MAX_FILES_DEFAULT

        except ValueError:
            QMessageBox.warning(self, "Entrée invalide", "Veuillez entrer des entiers valides.")
            return

        # Vérification des bornes
        if size <= 0 or size > SIZE_MAX_FILE_LIMIT:
            QMessageBox.warning(self, "Taille invalide", f"La taille maximale doit être entre 1 et {SIZE_MAX_FILE_LIMIT} Mo.")
            self.size_max_file.setText(str(SIZE_MAX_FILE_DEFAULT))
            return

        if number <= 0 or number > NUMBER_MAX_FILES_LIMIT:
            QMessageBox.warning(self, "Nombre invalide", f"Le nombre maximal de fichiers doit être entre 1 et {NUMBER_MAX_FILES_LIMIT}.")
            self.number_max_files.setText(str(NUMBER_MAX_FILES_DEFAULT))
            return

        # Si tout est bon j' émet le signal
        if size_text and number_text:
            # Les deux champs sont remplis
            self.configSizeSignal.emit(size)
            self.configNumberSignal.emit(number)
            print(f"Signal émis avec : taille = {size}, nombre = {number}")

        elif number_text:
            # Seulement number rempli
            self.configNumberSignal.emit(number)
            print(f"Signal émis avec : nombre = {number} (taille par défaut : {size})")

        elif size_text:
            # Seulement size rempli
            self.configSizeSignal.emit(size)
            print(f"Signal émis avec : taille = {size} (nombre par défaut : {number})")

        else:
            # Aucun champ rempli
            print(f"Valeurs par défaut prises : taille = {size}, nombre = {number}")

    def upload_file(self):
        """
        Affiche une PopUp à l'utilisateur pour sélectionner un fichier JSON.
        Les valeurs du fichier sont ensuite affichées dans les champs de configuration
        seulement si elles sont valides.
        """
        try:
            contenu, fichier = open_json_file(self, "Configuration")
            if contenu is None:
                return

            # Récupérer les valeurs avec fallback
            size_raw = contenu.get("size_max_file", SIZE_MAX_FILE_DEFAULT)
            number_raw = contenu.get("number_max_files", NUMBER_MAX_FILES_DEFAULT)

            # Conversion en entiers
            size = int(size_raw)
            number = int(number_raw)

            # Vérification des bornes
            if not (1 <= size <= SIZE_MAX_FILE_LIMIT):
                raise ValueError(f"Taille maximale hors limites : {size}")
            if not (1 <= number <= NUMBER_MAX_FILES_LIMIT):
                raise ValueError(f"Nombre maximal hors limites : {number}")

            # Mise à jour des champs uniquement si les valeurs sont valides
            self.size_max_file.setText(str(size))
            self.number_max_files.setText(str(number))

            show_message(
                title="Configuration chargée",
                text=f"Configuration chargée depuis :\n{os.path.basename(fichier)}",
                parent=self
            )

        except Exception as e:
            show_message(
                title="Erreur",
                text=f"Erreur lors de la lecture du fichier : {e}",
                icon=QMessageBox.Icon.Critical,
                parent=self
            )

    def save_config(self):
        """
        Enregistre la nouvelle configuration de l'utilisateur sous format json dans le repertoire Storage .

        Une PopUp s'affiche pour entrer le nom du fichier.

        S'il existe l'enregistrement échoue .Snn on a Succès d'enregistrement .


        :return:
        """
        self.size = self.size_max_file.text()
        self.number = self.number_max_files.text()

        if not self.size or not self.number:
            show_message("Avertissement",
                         f"Les champs sont vides",
                         QMessageBox.Icon.Warning)
            return
        config_data = {
            "size_max_file": self.size,
            "number_max_files": self.number
        }

        Save_data(self, config_data)







