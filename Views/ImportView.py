import os
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
     QTableView, QFileDialog, QMessageBox, QFrame,
      QScrollArea
)

from PySide6.QtCore import QSize, Qt, Slot, Signal, QTimer, QThreadPool
from PySide6.QtGui import  QResizeEvent
from Config.ConfigurationConf.config import SIZE_MAX_FILE_DEFAULT, NUMBER_MAX_FILES_DEFAULT
from Models.ImportModel import ImportModel
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.Detect_Columns import detect_global_schema
from Utils.Load_Qss import load_qss
import polars as pl
from Worker.ImportWorkerSignals import ImportWorker


class ImportView(QWidget):
    fichiers_importes = Signal(list)

    file_ndjson_signal=Signal(list)
    files_name_signal = Signal(list)
    schemas_detectes = Signal(dict)
    apercu_dataframe = Signal(object)

    def __init__(self):
        super().__init__()

        self.model = None
        self.table = None
        self.threadpool = None
        self.count_info = None
        self.size_info = None
        self.import_button = None
        self.browse_button = None
        self.field = None
        self.buttons_container = None
        self.input_container_layout = None
        self.input_container_widget = None
        self.desc_label = None
        self.card_layout = None
        self.results_section = None
        self.import_section = None
        self.content_container = None
        self.subtitle_label = None
        self.title_label = None
        self.scroll_area = None
        self.main_content_layout = None
        self.content_widget = None
        self.selected_files = None
        self._valeurs_config = (SIZE_MAX_FILE_DEFAULT, NUMBER_MAX_FILES_DEFAULT)
        self._is_mobile_layout = False
        self._current_width = 0

        self.style_sheet = load_qss("Import.qss")
        self.setStyleSheet(self.style_sheet)
        self.title_style = load_qss("Title.qss")

        self.setup_ui()



        self.resize_timer = QTimer()
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self.update_layout_for_size)

    def setup_ui(self):
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        # Widget contenu principal
        self.content_widget = QWidget()
        self.scroll_area.setWidget(self.content_widget)

        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.scroll_area)
        self.setLayout(main_layout)

        # Layout du contenu
        self.main_content_layout = QVBoxLayout(self.content_widget)
        self.setup_content_layout()

    def setup_content_layout(self):
        """Configure le layout du contenu avec gestion responsive"""
        self.main_content_layout.setSpacing(0)

        self.update_margins()

        # En-tête
        header_layout = self.create_header()


        self.main_content_layout.addWidget(header_layout)

        # Espacement adaptatif
        self.main_content_layout.addSpacing(30)

        # Contenu principal
        content_layout = self.create_responsive_content()
        self.main_content_layout.addWidget(content_layout)

        # Espacement flexible
        self.main_content_layout.addStretch()

    def update_margins(self):
        """Met à jour les marges selon la largeur de l'écran"""
        width = self.width()
        if width < 768:  # Mobile
            margins = 16
        elif width < 1024:  # Tablette
            margins = 24
        else:  # Desktop
            margins = 40

        self.main_content_layout.setContentsMargins(margins, 20, margins, 20)

    def create_header(self):
        widget = QWidget()
        header_layout = QVBoxLayout(widget)
        header_layout.setSpacing(8)

        self.title_label = create_title("Import")
        header_layout.addWidget(self.title_label)

        self.subtitle_label = create_subtitle("Import and manage your files")
        header_layout.addWidget(self.subtitle_label)

        return widget

    def create_responsive_content(self):
        container_widget = QWidget()
        self.content_container = QVBoxLayout(container_widget)
        self.content_container.setSpacing(20)

        self.import_section = self.create_import_section()
        self.content_container.addWidget(self.import_section)

        self.results_section = self.create_results_section()
        self.content_container.addWidget(self.results_section)

        return container_widget

    def create_import_section(self):
        """Crée la section d'import responsive"""
        import_card = QFrame()
        import_card.setStyleSheet("background-color: white;")
        import_card.setObjectName("import_card")
        import_card.setFrameStyle(QFrame.Shape.Box)

        # Layout adaptatif pour la carte
        self.card_layout = QVBoxLayout(import_card)
        self.update_card_margins()
        self.card_layout.setSpacing(20)

        # Titre de la section
        section_title = QLabel("File Import")
        section_title.setStyleSheet("background-color: white;")
        section_title.setObjectName("section_title")
        self.card_layout.addWidget(section_title)

        # Formulaire d'import responsive
        form_layout = self.create_responsive_import_form()
        self.card_layout.addWidget(form_layout)

        # Informations sur les limites responsive
        info_layout = self.create_responsive_info_section()
        self.card_layout.addWidget(info_layout)

        return import_card

    def update_card_margins(self):
        """Met à jour les marges de la carte selon la taille d'écran"""
        width = self.width()
        if width < 768:  # Mobile
            margins = 16
        elif width < 1024:  # Tablette
            margins = 20
        else:  # Desktop
            margins = 30

        self.card_layout.setContentsMargins(margins, margins - 5, margins, margins - 5)

    def create_responsive_import_form(self):
        """Crée le formulaire d'import avec layout adaptatif et retourne un QWidget"""
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(15)

        # Label descriptif
        self.desc_label = QLabel("Select files to import into your application")
        self.desc_label.setStyleSheet("background-color: white;")
        self.desc_label.setObjectName("form_description")
        self.desc_label.setWordWrap(True)
        form_layout.addWidget(self.desc_label)

        # Conteneur pour le champ et les boutons devient vertical sur mobile
        self.input_container_widget = QWidget()
        if self.width() < 768:
            self.input_container_layout = QVBoxLayout(self.input_container_widget)
        else:
            self.input_container_layout = QHBoxLayout(self.input_container_widget)
        self.input_container_layout.setSpacing(10)

        # Champ de saisie
        self.field = QLineEdit()
        self.field.setObjectName("file_input")
        self.field.setPlaceholderText("No files selected...")
        self.field.setReadOnly(True)
        self.update_field_height()

        if isinstance(self.input_container_layout, QHBoxLayout):
            self.input_container_layout.addWidget(self.field, stretch=1)
        else:
            self.input_container_layout.addWidget(self.field)

        # Conteneur pour les boutons
        self.buttons_container = self.create_responsive_buttons()
        self.input_container_layout.addWidget(self.buttons_container)

        # Ajouter le conteneur complet au formulaire
        form_layout.addWidget(self.input_container_widget)

        return form_widget

    def create_responsive_buttons(self):
        """Crée les boutons avec layout adaptatif et retourne un QWidget"""
        buttons_widget = QWidget()
        buttons_layout = QHBoxLayout(buttons_widget)
        buttons_layout.setSpacing(10)

        # Tailles adaptatives pour les boutons
        width = self.width()
        if width < 768:  # Mobile boutons plus petits
            button_height = 40
            browse_width = 100
            import_width = 80
            icon_size = 16
        elif width < 1024:  # Tablette
            button_height = 42
            browse_width = 110
            import_width = 90
            icon_size = 17
        else:  # Desktop
            button_height = 45
            browse_width = 120
            import_width = 100
            icon_size = 18

        # Bouton parcourir
        self.browse_button = cree_button("Browse Files", "import.svg", browse_width, button_height)
        self.browse_button.setObjectName("browse_button")
        self.browse_button.setIconSize(QSize(icon_size, icon_size))
        self.browse_button.clicked.connect(self.affichage_popimport)

        # Bouton import
        self.import_button = cree_button("Import", "", import_width, button_height)
        self.import_button.setObjectName("import_button")
        self.import_button.setStyleSheet("background-color: #3b82f6; color: white;")

        self.import_button.clicked.connect(self.ImportFiles)

        # Ajout des boutons selon le mode
        if width < 768:
            buttons_layout.addWidget(self.browse_button, stretch=1)
            buttons_layout.addWidget(self.import_button, stretch=1)
        else:
            buttons_layout.addWidget(self.browse_button)
            buttons_layout.addWidget(self.import_button)
            buttons_layout.addStretch()

        return buttons_widget

    def update_field_height(self):
        """Met à jour la hauteur du champ selon la taille d'écran"""
        width = self.width()
        if width < 768:  # Mobile
            height = 40
        elif width < 1024:  # Tablette
            height = 42
        else:  # Desktop
            height = 45

        self.field.setMinimumHeight(height)

    def create_responsive_info_section(self):
        """Crée la section d'informations responsive et retourne un QWidget"""
        info_widget = QWidget()

        # Layout qui devient vertical sur mobile
        width = self.width()
        if width < 768:
            info_layout = QVBoxLayout(info_widget)
            info_layout.setSpacing(8)
        else:
            info_layout = QHBoxLayout(info_widget)
            info_layout.setSpacing(20)

        # Informations sur les limites
        self.size_info = QLabel()
        self.size_info.setObjectName("info_label")
        self.size_info.setWordWrap(True)

        self.count_info = QLabel()
        self.count_info.setObjectName("info_label")
        self.count_info.setWordWrap(True)

        self.update_info_labels(self.size_info, self.count_info)

        info_layout.addWidget(self.size_info)
        info_layout.addWidget(self.count_info)

        if isinstance(info_layout, QHBoxLayout):
            info_layout.addStretch()

        return info_widget


    def update_info_labels(self, size_label, count_label):
        """Met à jour les labels d'information"""

        size_limit = self._valeurs_config[0]
        count_limit = self._valeurs_config[1]
        #je dois pas oublier de remplacer par les icones
        size_label.setText(f"📁 Max file size: {size_limit} MB")
        size_label.setStyleSheet("background-color: white;")
        count_label.setText(f"📊 Max files: {count_limit}")

    def create_results_section(self):
        """Crée la section des résultats responsive"""
        results_card = QFrame()
        results_card.setObjectName("results_card")
        results_card.setFrameStyle(QFrame.Shape.Box)

        card_layout = QVBoxLayout(results_card)
        self.update_results_card_margins(card_layout)
        card_layout.setSpacing(20)


        section_title = QLabel("Imported Files")
        section_title.setStyleSheet("background-color: white;")
        section_title.setObjectName("section_title")
        card_layout.addWidget(section_title)


        self.table = self.create_responsive_table()
        card_layout.addWidget(self.table)

        return results_card

    def update_results_card_margins(self, layout):
        """Met à jour les marges de la carte des résultats"""
        width = self.width()
        if width < 768:  # Mobile
            margins = 16
        elif width < 1024:  # Tablette
            margins = 20
        else:  # Desktop
            margins = 30

        layout.setContentsMargins(margins, margins - 5, margins, margins - 5)

    def create_responsive_table(self):
        """Crée un tableau responsive"""
        table = QTableView()
        table.setObjectName("enhanced_table")
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        # Configuration du tableau
        table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)
        table.setShowGrid(False)

        # Hauteur adaptative
        self.update_table_height(table)

        # Scroll horizontal sur mobile si nécessaire
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        return table

    def update_table_height(self, table):
        """Met à jour la hauteur du tableau selon la taille d'écran"""
        width = self.width()
        if width < 768:  # Mobile
            height = 250
        elif width < 1024:  # Tablette
            height = 275
        else:  # Desktop
            height = 300

        table.setMinimumHeight(height)

    def resizeEvent(self, event: QResizeEvent):
        """Gère le redimensionnement de la fenêtre"""
        super().resizeEvent(event)

        # Utilise un timer pour éviter les appels trop fréquents
        self.resize_timer.start(100)  # 100ms de délai

    def update_layout_for_size(self):
        """Met à jour le layout selon la nouvelle taille"""
        current_width = self.width()

        # Évite les mises à jour inutiles
        if abs(current_width - self._current_width) < 50:
            return

        self._current_width = current_width

        # Détermine si on passe en mode mobile
        was_mobile = self._is_mobile_layout
        self._is_mobile_layout = current_width < 768

        # Reconfigure le layout si nécessaire
        if was_mobile != self._is_mobile_layout:
            self.reconfigure_layout()

        # Met à jour les marges et tailles
        self.update_margins()
        if hasattr(self, 'card_layout'):
            self.update_card_margins()
        if hasattr(self, 'field'):
            self.update_field_height()
        if hasattr(self, 'table'):
            self.update_table_height(self.table)

    def reconfigure_layout(self):
        """Reconfigure complètement le layout pour la nouvelle taille"""
        # Sauvegarde les données actuelles
        selected_files = self.selected_files

        # Efface le contenu actuel
        self.clear_layout(self.main_content_layout)

        # Recrée le layout
        self.setup_content_layout()

        # Restaure les données
        self.selected_files = selected_files
        if selected_files:
            if len(selected_files) == 1:
                self.field.setText(os.path.basename(selected_files[0]))
            else:
                self.field.setText(f"{len(selected_files)} files selected")

    def clear_layout(self, layout):
        """Efface tous les éléments d'un layout"""
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                self.clear_layout(child.layout())



    # Méthodes existantes avec ajustements pour la responsivité
    @Slot(int)
    def set_max_file_size(self, maxsize):
        """Met à jour la taille maximale des fichiers"""
        self._valeurs_config = (maxsize,self._valeurs_config[1])
        if hasattr(self, 'size_info'):
            self.update_info_labels(self.size_info, self.count_info)

    @Slot(int)
    def set_max_file_count(self, maxcount):
        """Met à jour le nombre maximal de fichiers"""
        self._valeurs_config = (self._valeurs_config[0],maxcount)
        if hasattr(self, 'count_info'):
            self.update_info_labels(self.size_info, self.count_info)

    def affichage_popimport(self):
        """Affiche la boîte de dialogue pour sélectionner les fichiers"""
        fichiers, _ = QFileDialog.getOpenFileNames(
            self,
            "Select files to import",
            "",
            "JSON files (*.json);;All files (*.*)"
        )

        if fichiers:
            try:
                taille_max_mo, nombre_max  = self._valeurs_config
            except ValueError:
                QMessageBox.critical(self, "Error", "Invalid configuration.")
                return

            fichiers_valides = []
            fichiers_rejetes = []

            for f in fichiers:
                taille_mo = os.path.getsize(f) / (1024 * 1024)
                if taille_mo <= taille_max_mo:
                    fichiers_valides.append(f)
                    if len(fichiers_valides) >= nombre_max:
                        break
                else:
                    fichiers_rejetes.append(os.path.basename(f))

            if not fichiers_valides:
                QMessageBox.warning(
                    self,
                    "No files accepted",
                    "No files meet the size requirements."
                )
                return

            self.selected_files = fichiers_valides

            # Affichage amélioré dans le champ
            if len(fichiers_valides) == 1:
                self.field.setText(os.path.basename(fichiers_valides[0]))
            else:
                self.field.setText(f"{len(fichiers_valides)} files selected")

            # Message d'information si des fichiers ont été rejetés
            if fichiers_rejetes:
                rejected_text = ", ".join(fichiers_rejetes[:3])
                if len(fichiers_rejetes) > 3:
                    rejected_text += f" and {len(fichiers_rejetes) - 3} more..."

                QMessageBox.information(
                    self,
                    "Files filtered",
                    f"Selected: {len(fichiers_valides)} files\n"
                    f"Rejected (too large): {rejected_text}")

    def ImportFiles(self):
        if not self.selected_files:
            QMessageBox.warning(self, "Warning", "Please select at least one file.")
            return

        taille_max_mo,nombre_max = self._valeurs_config

        self.threadpool = QThreadPool.globalInstance()
        worker = ImportWorker(self.selected_files, nombre_max, taille_max_mo)

        def handle_finished(colonnes, ndjson_files, fichiers_valides, schemas, apercu):
            self.afficher_dans_table(fichiers_valides)
            self.fichiers_importes.emit(colonnes)
            self.file_ndjson_signal.emit(ndjson_files)
            self.files_name_signal.emit(fichiers_valides)
            self.schemas_detectes.emit(schemas)
            self.apercu_dataframe.emit(apercu)

            QMessageBox.information(self, "Import successful", f"Successfully imported {len(fichiers_valides)} files.")

        def handle_error(error_msg):
            QMessageBox.critical(self, "Import error", f"An error occurred during import:\n{error_msg}")

        worker.signals.finished.connect(handle_finished)
        worker.signals.error.connect(handle_error)

        self.threadpool.start(worker)

    def filtrer_fichiers_valides(self):
        """Filtre les fichiers selon les critères de configuration"""
        nombre_max, taille_max_mo = self._valeurs_config
        taille_max_mo = float(taille_max_mo)
        fichiers_valides = []

        for f in self.selected_files:
            taille_mo = os.path.getsize(f) / (1024 * 1024)
            if taille_mo <= taille_max_mo:
                fichiers_valides.append(f)
            if len(fichiers_valides) >= nombre_max:
                break

        return fichiers_valides

    def afficher_dans_table(self, fichiers_valides):
        """Affiche les fichiers dans le tableau avec un style responsive"""
        headers = ["Ref", "File Name", "Size (MB)", "Status"]
        self.model = ImportModel([], headers)
        self.table.setModel(self.model)

        for i, fichier in enumerate(fichiers_valides):
            ref = f"FIL-{i:03d}"
            name = os.path.basename(fichier)
            size = round(os.path.getsize(fichier) / (1024 * 1024), 2)
            status = "✓ Ready"

            row_position = self.model.rowCount()
            self.model.insertRows(row_position, 1)

            self.model.setData(self.model.index(row_position, 0), ref, Qt.EditRole)
            self.model.setData(self.model.index(row_position, 1), name, Qt.EditRole)
            self.model.setData(self.model.index(row_position, 2), f"{size}", Qt.EditRole)
            self.model.setData(self.model.index(row_position, 3), status, Qt.EditRole)

        # Ajustement responsive des colonnes
        self.adjust_table_columns()

    def adjust_table_columns(self):
        """Ajuste les colonnes du tableau selon la taille d'écran"""
        if not hasattr(self, 'table') or not self.table.model():
            return

        width = self.width()

        if width < 768:  # Mobile - colonnes plus petites
            self.table.setColumnWidth(0, 60)  # Ref
            self.table.setColumnWidth(1, 200)  # File Name
            self.table.setColumnWidth(2, 80)  # Size
            self.table.setColumnWidth(3, 80)  # Status
        elif width < 1024:  # Tablette
            self.table.setColumnWidth(0, 80)  # Ref
            self.table.setColumnWidth(1, 300)  # File Name
            self.table.setColumnWidth(2, 90)  # Size
            self.table.setColumnWidth(3, 90)  # Status
        else:  # Desktop
            self.table.setColumnWidth(0, 100)  # Ref
            self.table.setColumnWidth(1, 400)  # File Name
            self.table.setColumnWidth(2, 100)  # Size
            self.table.setColumnWidth(3, 100)  # Status

    def emit_signaux_import(self, ndjson_files):
        try:
            schemas = detect_global_schema(ndjson_files)  # Dictionnaire {nom_colonne: type_str}

            # ✅ Vérifie que c’est bien un dictionnaire
            if not isinstance(schemas, dict):
                raise ValueError("Le schéma détecté n'est pas un dictionnaire valide.")

            colonnes = list(schemas.keys())

            # ✅ Émission des signaux
            self.fichiers_importes.emit(colonnes)
            self.file_ndjson_signal.emit(ndjson_files)
            self.files_name_signal.emit(self.selected_files)
            self.schemas_detectes.emit(schemas)

        except Exception as e:
            print(f"[Erreur] Échec de détection des schémas : {e}")

    def generer_apercu_depuis_fichiers(self, ndjson_dir):
        """Génère un aperçu à partir du dossier contenant les fichiers NDJSON"""
        try:
            if not Path(ndjson_dir).exists():
                print(f"Le répertoire NDJSON n'existe pas : {ndjson_dir}")
                return

            df = pl.scan_ndjson(
                source=str(ndjson_dir),
                batch_size=100_000,
                low_memory=False,
                ignore_errors=True
            )

            resultat = df.collect(
                type_coercion=True,
                engine="streaming",
                comm_subplan_elim=True,
                comm_subexpr_elim=True
            )

            if resultat.is_empty():
                print(f"Aucun contenu NDJSON valide trouvé dans {ndjson_dir}")
                return

            apercu_df = resultat.head(100)
            self.apercu_dataframe.emit(apercu_df)

        except Exception as e:
            print(f"Erreur lors de la génération de l'aperçu : {e}")