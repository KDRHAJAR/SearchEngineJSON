from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QMessageBox, QFrame,
     QSizePolicy, QScrollArea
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
        self.form_layout = None
        self.size_max_file = None
        self.number_card = None
        self.content_card = None
        self.section_title = None
        self.number_max_files = None
        self.buttons_layout = None
        self.size_card = None
        self.subtitle = None
        self.card_layout = None
        self.title = None
        self.header_layout = None
        self.content_layout = None
        self.style_sheet = load_qss("Configuration.qss")
        self.title_style = load_qss("Title.qss")
        self.current_width = None
        self.is_mobile_layout = False
        self.init_ui()


    def init_ui(self):

        self.setStyleSheet(self.style_sheet)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)


        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)


        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)


        self.content_layout = content_layout
        self.update_margins()


        self.header_layout = self.create_header()
        content_layout.addWidget(self.header_layout)


        content_layout.addSpacing(30)


        self.content_card = self.create_content_card()
        content_layout.addWidget(self.content_card)


        content_layout.addStretch()

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
        self.setLayout(main_layout)

    def update_margins(self):
        """Met à jour les marges en fonction de la taille de l'écran"""
        screen_width = self.width() if self.width() > 0 else 1200

        if screen_width <= 600:  # Mobile
            margins = (20, 20, 20, 20)
            self.is_mobile_layout = True
        elif screen_width <= 900:  # Tablette
            margins = (30, 25, 30, 25)
            self.is_mobile_layout = False
        else:  # Desktop
            margins = (40, 30, 40, 30)
            self.is_mobile_layout = False

        if hasattr(self, 'content_layout'):
            self.content_layout.setContentsMargins(*margins)

    def create_header(self):
        """Crée l'en-tête avec titre et sous-titre adaptatif, retourne un QWidget"""
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setSpacing(8)

        # Titre principal
        self.title = create_title("Configuration")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter if self.is_mobile_layout
                                else Qt.AlignmentFlag.AlignLeft)
        header_layout.addWidget(self.title)

        # Sous-titre
        self.subtitle = create_subtitle("Configure your App")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter if self.is_mobile_layout
                                   else Qt.AlignmentFlag.AlignLeft)
        header_layout.addWidget(self.subtitle)

        return header_widget

    def create_content_card(self):
        """Crée la carte principale contenant le formulaire adaptatif"""
        # Frame principale (carte)
        card_frame = QFrame()
        card_frame.setObjectName("config_card")
        card_frame.setFrameStyle(QFrame.Shape.Box)

        # Politique de taille adaptative
        card_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        # Layout de la carte avec marges adaptatives
        self.card_layout = QVBoxLayout(card_frame)
        self.update_card_margins()

        # Titre de la section
        self.section_title = QLabel("Application Settings")
        self.section_title.setObjectName("section_title")
        self.update_section_alignment()
        self.card_layout.addWidget(self.section_title)

        # Formulaire
        self.form_layout = self.create_enhanced_form()
        self.card_layout.addWidget(self.form_layout)

        # Espacement adaptatif
        self.card_layout.addSpacing(15 if self.is_mobile_layout else 20)

        # Boutons
        self.buttons_layout = self.create_enhanced_buttons()
        self.card_layout.addWidget(self.buttons_layout)

        return card_frame

    def update_card_margins(self):
        """Met à jour les marges de la carte selon la taille d'écran"""
        if self.is_mobile_layout:
            margins = (20, 25, 20, 25)
            spacing = 20
        else:
            margins = (40, 35, 40, 35)
            spacing = 30

        if hasattr(self, 'card_layout'):
            self.card_layout.setContentsMargins(*margins)
            self.card_layout.setSpacing(spacing)

    def update_section_alignment(self):
        """Met à jour l'alignement du titre de section"""
        if hasattr(self, 'section_title'):
            alignment = (Qt.AlignmentFlag.AlignCenter if self.is_mobile_layout
                         else Qt.AlignmentFlag.AlignLeft)
            self.section_title.setAlignment(alignment)

    def create_enhanced_form(self):
        """Crée un formulaire adaptatif et retourne un QWidget"""
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)

        spacing = 15 if self.is_mobile_layout else 20
        form_layout.setSpacing(spacing)

        # Champ taille maximale
        self.size_card = self.create_input_card(
            "File Size Limit",
            f"Maximum file size allowed (up to {SIZE_MAX_FILE_LIMIT} MB)",
            "size_max_file"
        )
        form_layout.addWidget(self.size_card)

        # Champ nombre maximum
        self.number_card = self.create_input_card(
            "Files Count Limit",
            f"Maximum number of files allowed (up to {NUMBER_MAX_FILES_LIMIT})",
            "number_max_files"
        )
        form_layout.addWidget(self.number_card)

        return form_widget

    def create_input_card(self, title, description, field_type):
        """Crée une carte adaptative pour un champ de saisie"""
        # Frame de la carte
        card = QFrame()
        card.setObjectName("input_card")
        card.setFrameStyle(QFrame.Shape.Box)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        # Layout de la carte avec marges adaptatives
        card_layout = QVBoxLayout(card)

        margins = (15, 15, 15, 15) if self.is_mobile_layout else (20, 20, 20, 20)
        spacing = 10 if self.is_mobile_layout else 12

        card_layout.setContentsMargins(*margins)

        card_layout.setSpacing(spacing)

        # Titre du champ
        title_label = QLabel(title)
        title_label.setObjectName("input_title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter if self.is_mobile_layout
                                 else Qt.AlignmentFlag.AlignLeft)
        card_layout.addWidget(title_label)

        # Description
        desc_label = QLabel(description)
        desc_label.setObjectName("input_description")
        desc_label.setWordWrap(True)
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter if self.is_mobile_layout
                                else Qt.AlignmentFlag.AlignLeft)
        card_layout.addWidget(desc_label)

        # Champ de saisie avec taille adaptative
        if field_type == "size_max_file":
            self.size_max_file = QLineEdit(str(SIZE_MAX_FILE_DEFAULT))
            self.size_max_file.setValidator(QIntValidator(1, SIZE_MAX_FILE_LIMIT, self))
            self.size_max_file.setObjectName("enhanced_input")
            self.size_max_file.setPlaceholderText("Enter max size (MB)")
            self.size_max_file.textEdited.connect(self.emettre_config)
            input_field = self.size_max_file
        else:
            self.number_max_files = QLineEdit(str(NUMBER_MAX_FILES_DEFAULT))
            self.number_max_files.setValidator(QIntValidator(1, NUMBER_MAX_FILES_LIMIT, self))
            self.number_max_files.setObjectName("enhanced_input")
            self.number_max_files.setPlaceholderText("Enter max files count")
            self.number_max_files.textEdited.connect(self.emettre_config)
            input_field = self.number_max_files

        # Hauteur minimum adaptative pour les champs de saisie
        min_height = 35 if self.is_mobile_layout else 40
        input_field.setMinimumHeight(min_height)
        card_layout.addWidget(input_field)

        return card

    def create_enhanced_buttons(self):
        """Crée les boutons avec un layout adaptatif et retourne un QWidget"""
        buttons_widget = QWidget()

        if self.is_mobile_layout:
            layout = QVBoxLayout(buttons_widget)
            layout.setSpacing(10)
            button_width = None  # largeur automatique
            button_height = 45
        else:
            layout = QHBoxLayout(buttons_widget)
            layout.setSpacing(15)
            button_width = 180
            button_height = 40

        # Bouton Upload
        upload_btn = cree_button("Upload Configuration", "upload.svg",
                                 button_width or 200, button_height)
        upload_btn.setObjectName("primary_button")
        upload_btn.setIconSize(QSize(18, 18))
        upload_btn.clicked.connect(self.upload_file)

        if button_width is None:
            upload_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        # Bouton Save
        save_btn = cree_button("Save Configuration", "save.svg",
                               button_width or 200, button_height)
        save_btn.setObjectName("secondary_button")
        save_btn.setIconSize(QSize(18, 18))
        save_btn.clicked.connect(self.save_config)

        if button_width is None:
            save_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        # Ajout des boutons selon le mode
        if self.is_mobile_layout:
            layout.addWidget(upload_btn)
            layout.addWidget(save_btn)
        else:
            layout.addStretch()
            layout.addWidget(upload_btn)
            layout.addWidget(save_btn)
            layout.addStretch()

        return buttons_widget

    def resizeEvent(self, event):
        """Gère le redimensionnement de la fenêtre"""
        super().resizeEvent(event)

        new_width = event.size().width()

        # Ne reconstruire l'interface que si on change de catégorie de taille
        if self.current_width is None:
            self.current_width = new_width
            return

        was_mobile = self.current_width <= 600
        is_now_mobile = new_width <= 600

        if was_mobile != is_now_mobile:
            self.current_width = new_width
            self.rebuild_responsive_ui()
        else:
            self.current_width = new_width
            self.update_margins()

    def rebuild_responsive_ui(self):
        """Reconstruit l'interface pour s'adapter à la nouvelle taille"""
        # Sauvegarder les valeurs actuelles
        size_value = self.size_max_file.text() if hasattr(self, 'size_max_file') else str(SIZE_MAX_FILE_DEFAULT)
        number_value = self.number_max_files.text() if hasattr(self, 'number_max_files') else str(
            NUMBER_MAX_FILES_DEFAULT)

        # Déterminer le nouveau layout
        self.is_mobile_layout = self.current_width <= 600

        # Reconstruire les composants qui changent avec la responsivité
        self.update_margins()

        # Mettre à jour l'alignement des titres
        if hasattr(self, 'title'):
            self.title.setAlignment(Qt.AlignmentFlag.AlignCenter if self.is_mobile_layout
                                    else Qt.AlignmentFlag.AlignLeft)
        if hasattr(self, 'subtitle'):
            self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter if self.is_mobile_layout
                                       else Qt.AlignmentFlag.AlignLeft)

        # Reconstruire la carte de contenu
        if hasattr(self, 'content_card'):
            # Supprimer l'ancienne carte
            self.content_card.setParent(None)

            # Créer une nouvelle carte adaptée
            self.content_card = self.create_content_card()

            # Restaurer les valeurs
            if hasattr(self, 'size_max_file'):
                self.size_max_file.setText(size_value)
            if hasattr(self, 'number_max_files'):
                self.number_max_files.setText(number_value)

            # Ajouter la nouvelle carte au layout
            self.content_layout.addWidget(self.content_card)



    def emettre_config(self):
        """
        Émet le signal contenant les valeurs de configuration saisies par l'utilisateur.
        Version améliorée avec validation en temps réel.
        """
        size_text = self.size_max_file.text()
        print(f"debut de emettre size_texte est {size_text}")
        number_text = self.number_max_files.text()
        print(f"debut de emettre Numbermax est {number_text}")

        try:
            size = int(size_text) if size_text else SIZE_MAX_FILE_DEFAULT
            number = int(number_text) if number_text else NUMBER_MAX_FILES_DEFAULT

        except ValueError:
            self.show_inline_error("Please enter valid integers.")
            return

        # Vérification des bornes avec messages plus clairs
        if size <= 0 or size > SIZE_MAX_FILE_LIMIT:
            self.show_inline_error(f"File size must be between 1 and {SIZE_MAX_FILE_LIMIT} MB.")
            self.size_max_file.setText(str(SIZE_MAX_FILE_DEFAULT))
            return

        if number <= 0 or number > NUMBER_MAX_FILES_LIMIT:
            self.show_inline_error(f"Number of files must be between 1 and {NUMBER_MAX_FILES_LIMIT}.")
            self.number_max_files.setText(str(NUMBER_MAX_FILES_DEFAULT))
            return

        # Émettre les signaux
        if size_text and number_text:
            self.configSizeSignal.emit(size)
            self.configNumberSignal.emit(number)
            print(f"Configuration updated: size = {size} MB, files = {number}")
        elif number_text:
            self.configNumberSignal.emit(number)
            print(f"Files limit updated: {number}")
        elif size_text:
            self.configSizeSignal.emit(size)
            print(f"Size limit updated: {size} MB")

    def show_inline_error(self, message):
        """Affiche une erreur de manière plus discrète"""
        QMessageBox.warning(self, "Invalid Input", message)

    def upload_file(self):
        """Version améliorée du chargement de fichier avec émission de signaux"""
        try:
            contenu, fichier = open_json_file(self, "Configuration")
            if contenu is None:
                return

            # Récupérer et valider les valeurs
            size_raw = contenu.get("size_max_file", SIZE_MAX_FILE_DEFAULT)
            number_raw = contenu.get("number_max_files", NUMBER_MAX_FILES_DEFAULT)

            size = int(size_raw)
            number = int(number_raw)

            # Vérification des bornes
            if not (1 <= size <= SIZE_MAX_FILE_LIMIT):
                raise ValueError(f"File size out of bounds: {size}")
            if not (1 <= number <= NUMBER_MAX_FILES_LIMIT):
                raise ValueError(f"Number of files out of bounds: {number}")

            # Mise à jour des champs
            self.size_max_file.setText(str(size))
            self.number_max_files.setText(str(number))

            # Émettre les signaux une fois les valeurs chargées
            self.configSizeSignal.emit(size)
            self.configNumberSignal.emit(number)

            show_message(
                title="Configuration Loaded",
                text=f"Configuration successfully loaded from:\n{os.path.basename(fichier)}",
                parent=self
            )

        except Exception as e:
            show_message(
                title="Error",
                text=f"Error loading configuration file:\n{str(e)}",
                icon=QMessageBox.Icon.Critical,
                parent=self
            )

    def save_config(self):
        """Version améliorée de la sauvegarde"""
        size_text = self.size_max_file.text()
        number_text = self.number_max_files.text()

        if not size_text or not number_text:
            show_message(
                title="Incomplete Configuration",
                text="Please fill in all fields before saving.",
                icon=QMessageBox.Icon.Warning,
                parent=self
            )
            return

        try:
            # Validation des valeurs
            size = int(size_text)
            number = int(number_text)

            if not (1 <= size <= SIZE_MAX_FILE_LIMIT) or not (1 <= number <= NUMBER_MAX_FILES_LIMIT):
                raise ValueError("Values are out of allowed range")

            config_data = {
                "size_max_file": size,
                "number_max_files": number
            }

            Save_data(self, config_data)

        except ValueError :
            show_message(
                title="Invalid Configuration",
                text=f"Please check that all values are within the allowed ranges.",
                icon=QMessageBox.Icon.Warning,
                parent=self
            )