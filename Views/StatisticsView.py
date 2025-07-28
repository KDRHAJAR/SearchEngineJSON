from PySide6.QtWidgets import (
    QWidget, QLabel, QTableWidget, QTableWidgetItem,
    QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QSizePolicy, QMessageBox, QDialog, QHeaderView, QComboBox,
    QPushButton, QTextEdit, QTableView, QScrollArea
)
from PySide6.QtGui import QPixmap, QColor
from PySide6.QtCore import Qt, Signal
import os
from typing import List, Counter

from Config.CheminIcons import image_path
from Delegate.ComplexFieldDelegate import ComplexFieldDelegate
from Models.FilteredData import FilteredData
from Utils.ColumnSelectionDialog import ColumnSelectionDialog
from Utils.Create_Button import cree_button

from Utils.Load_Qss import load_qss
from Utils.SchemaViewerPopup import SchemaViewerPopup
import polars as pl

from Utils.StatsTools.NullColumnsPopup import NullColumnsPopup

from Views.VisualisationView import safe_json_convert


class ModernCard(QFrame):
    def __init__(self, hover_effect=True):
        super().__init__()
        self.hover_effect = hover_effect
        self.setObjectName("modern_card")
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setFrameShadow(QFrame.Shadow.Plain)


class InfoCard(ModernCard):
    def __init__(self, title: str, value, icon_path: str = None, color: str = "blue"):
        super().__init__(hover_effect=True)
        self.setStyleSheet("background-color: white;")
        self.color = color
        self.setMinimumHeight(100)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setup_ui(title, value, icon_path)

    def setup_ui(self, title: str, value, icon_path: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        # Header avec icône — encapsulé dans un QWidget
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setObjectName("info_card_title")
        header_layout.addWidget(title_label)

        if icon_path:
            icon_label = QLabel()
            pixmap = QPixmap(os.path.join(image_path, icon_path)).scaled(
                20, 20, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            icon_label.setPixmap(pixmap)
            icon_label.setObjectName(f"icon_{self.color}")
            header_layout.addWidget(icon_label)

        header_layout.addStretch()

        layout.addWidget(header_widget)

        # Valeur principale
        if isinstance(value, str):
            value_label = QLabel(value)
        else:
            value_label = value

        value_label.setObjectName("info_card_value")
        layout.addWidget(value_label)

        # Ligne de couleur en bas
        color_line = QFrame()
        color_line.setFixedHeight(3)
        color_line.setObjectName(f"color_line_{self.color}")
        layout.addWidget(color_line)


class StatisticsView(QWidget):
    signal_afficher_schema = Signal(list)

    def __init__(self):
        super().__init__()
        self.apercu_widget = None
        self.setStyleSheet(load_qss("Statistics.qss"))

        self.number_of_files_label = None
        self.number_of_columns_label = None
        self.null_column_card = None
        self.schemas = []
        self.setUpUi()

    def setUpUi(self):
        # Création du layout principal de type QGridLayout
        layout = QGridLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Création des deux parties principales
        self.rightpart = self.create_sidebar_widget()
        self.rightpart.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.rightpart, 0, 0)

        self.right_container = self.create_right_container()
        self.right_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.right_container, 0, 1)

        # Définir les proportions de la grille
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 3)

        # Emballer dans un widget intermédiaire pour la scroll area
        main_widget = QWidget()
        main_widget.setLayout(layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(main_widget)

        # Ajouter la scroll_area au layout final du widget principal
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll_area)
        self.setLayout(main_layout)

    def create_sidebar_widget(self):
        sidebar = QWidget()
        sidebar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        layout.addWidget(self.create_title_card())
        layout.addWidget(self.create_schema_card())

        self.null_column_card = self.create_null_column_card([])
        layout.addWidget(self.null_column_card)

        layout.addStretch()
        layout.addWidget(self.create_analysis_card())
        layout.addWidget(self.create_duplicates_card())

        return sidebar  

    def create_right_container(self):
        container = QWidget()
        layout = QGridLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)

        # Labels pour les statistiques
        self.number_of_files_label = QLabel("0")
        self.number_of_columns_label = QLabel("0")
        self.size_of_files_label = QLabel("0")
        self.number_of_lines_label = QLabel("0")
        self.percent_lignes_label = QLabel("0 %")
        self.percent_lignes_label.setObjectName("percent_label_red_large")  # ou un autre style

        # Cartes d'information avec couleurs différentes
        layout.addWidget(InfoCard("Nombre de fichiers", self.number_of_files_label, "infofiles.png", "blue"), 0, 0)
        layout.addWidget(InfoCard("Nombre de lignes", self.number_of_lines_label, "lineinfo.png", "red"), 0, 1)
        layout.addWidget(InfoCard("Nombre de colonnes", self.number_of_columns_label, "colonne.png", "orange"), 0, 2)
        layout.addWidget(InfoCard("Taille des fichiers", self.size_of_files_label, "size.png", "green"), 0, 3)

        # Aperçu des données
        self.apercu_widget = QLabel("Aucune donnée à afficher.")
        self.apercu_widget.setAlignment(Qt.AlignCenter)
        self.apercu_widget.setObjectName("no_data_center")
        layout.addWidget(self.apercu_widget, 1, 0, 1, 4)



        return container

    def create_title_card(self):
        card = ModernCard(hover_effect=False)
        card.setStyleSheet("background-color: white;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        # Titre principal
        title = QLabel("Statistiques")
        title.setObjectName("main_title")
        layout.addWidget(title)

        # Sous-titre
        subtitle = QLabel("Analyse des données")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        # Image avec style amélioré
        if os.path.exists(os.path.join(image_path, "Statistiqueimage.png")):
            pixmap = QPixmap(os.path.join(image_path, "Statistiqueimage.png")).scaled(
                80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            image_label = QLabel()
            image_label.setPixmap(pixmap)
            image_label.setAlignment(Qt.AlignCenter)
            image_label.setObjectName("image_container")
            layout.addWidget(image_label)

        return card

    def create_schema_card(self):
        card = ModernCard()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        title = QLabel("Schémas des fichiers")
        title.setStyleSheet("background-color: white;")
        title.setObjectName("card_title")
        layout.addWidget(title)

        # Bouton stylisé
        bouton = cree_button("Visualiser le schéma", "loop.svg", 200, 25)
        bouton.setObjectName("btn_blue")
        bouton.clicked.connect(self.ouvrir_schema_viewer)
        layout.addWidget(bouton)

        return card

    def create_null_column_card(self, stats: List[tuple[str, float]]):
        card = ModernCard()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        title = QLabel("Colonnes incomplètes")
        title.setStyleSheet("background-color: white;")
        title.setObjectName("card_title")
        layout.addWidget(title)

        if not stats:
            no_data_label = QLabel("Aucune donnée disponible.")
            no_data_label.setStyleSheet("background-color: white;")
            no_data_label.setObjectName("no_data_label")
            layout.addWidget(no_data_label)
        else:
            # Statistique moyenne
            moyenne_nulls = round(100 - sum(taux for _, taux in stats) / len(stats), 2)
            percent_label = QLabel(f"{moyenne_nulls}% de valeurs nulles en moyenne")
            percent_label.setObjectName("percent_label_red")
            layout.addWidget(percent_label)



        bouton = cree_button("Table des colonnes", "display.svg", 200, 25)
        bouton.setObjectName("btn_orange")
        bouton.clicked.connect(lambda: self.ouvrir_table_colonnes(stats))
        layout.addWidget(bouton)

















        return card

    def create_analysis_card(self):
        card = ModernCard()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        title = QLabel("Selectionner des colonnes")
        title.setStyleSheet("background-color: white;")
        title.setObjectName("card_title")
        layout.addWidget(title)



        bouton = cree_button("Voir ", "line.svg", 200, 25)
        bouton.clicked.connect(self.popup_selection_colonnes_depuis_schema)
        bouton.setObjectName("btn_green")
        layout.addWidget(bouton)

        return card

    def popup_selection_colonnes_depuis_schema(self):
        if not self.schemas:
            QMessageBox.warning(self, "Avertissement", "Aucun schéma disponible. Importez d'abord les fichiers.")
            return

        # Correction : self.schemas est un dictionnaire, on prend les clés (noms des colonnes)
        colonnes = list(self.schemas.keys())

        dialog = ColumnSelectionDialog(colonnes, colonnes[:5])

        if dialog.exec():
            colonnes_choisies = dialog.selected_columns
            if colonnes_choisies:
                self.afficher_apercu_par_colonnes(colonnes_choisies)



    def afficher_apercu_par_colonnes(self, colonnes):
        if not hasattr(self, 'apercu_dataframe') or self.apercu_dataframe is None:
            QMessageBox.warning(self, "Erreur", "Aucune donnée chargée pour l'aperçu.")
            return

        try:

            df = self.apercu_dataframe
            if not isinstance(df, pl.DataFrame):
                QMessageBox.critical(self, "Erreur", "Les données ne sont pas un DataFrame Polars valide.")
                return

            # Filtrer uniquement les colonnes valides
            colonnes_valides = [col for col in colonnes if col in df.columns]
            if not colonnes_valides:
                QMessageBox.information(self, "Colonnes non valides",
                                        "Aucune des colonnes sélectionnées n'existe dans les données.")
                return

            df_filtré = df.select(colonnes_valides)

            # Conversion des colonnes complexes en chaînes lisibles
            for col in colonnes_valides:
                try:
                    df_filtré = df_filtré.with_columns(
                        pl.col(col).map_elements(safe_json_convert, return_dtype=pl.Utf8).alias(col)
                    )
                except Exception as e:
                    print(f"Erreur conversion colonne {col} : {e}")

            # Affichage de l'aperçu filtré
            self.afficher_apercu(df_filtré)

        except Exception as e:
            print(f"Erreur lors de l'affichage d'aperçu filtré : {e}")

    def mettre_a_jour_colonnes_visibles(self, colonnes: list[str]):
        if not hasattr(self, 'apercu_dataframe'):
            QMessageBox.warning(self, "Erreur", "Aucune donnée de base disponible.")
            return

        try:
            df = self.apercu_dataframe

            # On filtre les colonnes sélectionnées
            df_filtré = df.select([col for col in colonnes if col in df.columns])

            self.afficher_apercu(df_filtré)

        except Exception as e:
            print(f"Erreur lors de la mise à jour de l’aperçu : {e}")


    def create_duplicates_card(self):
        card = ModernCard()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        title = QLabel("Valeurs en double")
        title.setStyleSheet("background-color: white;")
        title.setObjectName("card_title")
        layout.addWidget(title)

        self.percent_doublons_label = QLabel("0 %")
        self.percent_doublons_label.setObjectName("percent_label_red_large")
        layout.addWidget(self.percent_doublons_label)


        bouton = cree_button("Voir les doublons", "duplica.svg", 200, 25)
        bouton.clicked.connect(self.afficher_popup_doublons)
        bouton.setObjectName("btn_red")
        layout.addWidget(bouton)

        return card

    def get_number_of_files(self, file_list: List[str]):
        if self.number_of_files_label:
            self.number_of_files_label.setText(str(len(file_list)))

    def get_number_of_Columns(self, column_list: List[str]):
        if self.number_of_columns_label:
            self.number_of_columns_label.setText(str(len(set(column_list))))

    def recevoir_schemas(self, schemas: dict):
        if hasattr(schemas, 'to_dict'):
            # Si c'est un Schema Polars, on convertit
            self.schemas = schemas.to_dict()
        elif isinstance(schemas, dict):
            self.schemas = schemas
        else:
            self.schemas = {}
        print(f"Schémas reçus : {self.schemas}")

    def ouvrir_schema_viewer(self):
        if not self.schemas:
            QMessageBox.warning(
                self, "Schéma indisponible",
                "Veuillez importer des fichiers pour afficher les schémas."
            )
            return

        # Correction : on passe les schémas sous forme de paires (colonne, type)

        popup = SchemaViewerPopup(self.schemas, self)
        popup.exec()

    def size_imported(self, file_paths: List[str]):
        total_bytes = sum(os.path.getsize(f) for f in file_paths if os.path.exists(f))

        if total_bytes < 1024:
            size_str = f"{total_bytes} o"
        elif total_bytes < 1024 ** 2:
            size_str = f"{total_bytes / 1024:.2f} Ko"
        elif total_bytes < 1024 ** 3:
            size_str = f"{total_bytes / 1024 ** 2:.2f} Mo"
        else:
            size_str = f"{total_bytes / 1024 ** 3:.2f} Go"

        if self.size_of_files_label:
            self.size_of_files_label.setText(size_str)

    def afficher_apercu(self, df):
        # Convertir toutes les colonnes en chaînes lisibles
        for col in df.columns:
            try:
                df= df.with_columns(
                    pl.col(col).map_elements(safe_json_convert, return_dtype=pl.Utf8).alias(col)
                )
            except Exception as e:
                print(f"Erreur conversion colonne {col} : {e}")


        self.apercu_dataframe = df

        layout = self.right_container.layout()

        if self.apercu_widget is not None:
            self.apercu_widget.setParent(None)

        self.apercu_widget = self.create_apercu_table(df)
        layout.addWidget(self.apercu_widget, 1, 0, 1, 4)

        self.number_of_lines_label.setText(str(len(df)))
        self.number_of_lines_label.setText(f"{min(100, len(df))}")

        pourcentage_null_lignes = self.calculer_pourcentage_lignes_incompletes(df)
        self.percent_lignes_label.setText(f"{pourcentage_null_lignes} %")

        pourcentage_doublons, colonnes_doublons = self.detecter_colonnes_dupliquees(df)
        self.percent_doublons_label.setText(f"{pourcentage_doublons}% - {len(colonnes_doublons)} détectées")



    def create_apercu_table(self, df):
        if isinstance(df, list):
            try:
                df = pl.from_dicts(df)
            except Exception:
                return QLabel("Erreur de conversion des données.")

        if not isinstance(df, pl.DataFrame) or df.is_empty():
            label = QLabel("Aucune donnée à afficher.")
            label.setAlignment(Qt.AlignCenter)
            label.setObjectName("no_data_center")
            return label

        table = QTableView()
        table.setItemDelegate(ComplexFieldDelegate())
        self.model = FilteredData(df)
        table.setModel(self.model)
        table.setItemDelegate(ComplexFieldDelegate())

        table.setWordWrap(False)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        table.horizontalHeader().setStretchLastSection(True)
        table.resizeColumnsToContents()
        table.resizeRowsToContents()

        # double-clic pour voir valeur complète
        table.doubleClicked.connect(
            lambda index: self.afficher_cellule_complete(
                str(self.model._df.get_column(self.model._df.columns[index.column()])[index.row()])
            )
        )

        self.table = table
        return table

    def update_null_column_card(self, fichiers: List[str]):
        if not fichiers:
            print("Aucun fichier fourni.")
            return

        # Limiter à 10 fichiers NDJSON
        fichiers_ndjson = fichiers[:10]

        try:
            # Scanner et collecter jusqu'à 1000 lignes
            df = pl.scan_ndjson(fichiers_ndjson).head(1000).collect()
        except Exception as e:
            print(f"Erreur lors de la lecture des fichiers NDJSON : {e}")
            return

        # Calcul des statistiques de complétion
        stats = []
        total_rows = df.height

        for col in df.columns:
            non_nulls = df[col].is_not_null().sum()
            taux = round((non_nulls / total_rows) * 100, 2)
            stats.append((col, taux))

        # Trier par taux croissant
        stats.sort(key=lambda x: x[1])

        if not stats:
            print("Aucune statistique trouvée.")
            return

        # Supprimer l'ancienne carte si elle existe
        if hasattr(self, 'null_column_card') and self.null_column_card:
            self.null_column_card.setParent(None)
            self.null_column_card = None

        # Créer et insérer la nouvelle carte
        self.null_column_card = self.create_null_column_card(stats)

        layout = self.rightpart.layout()
        if layout:
            layout.insertWidget(2, self.null_column_card)
        else:
            print("Erreur : layout de rightpart introuvable.")

    def ouvrir_table_colonnes(self, stats: list[tuple[str, float]]):
        popup = NullColumnsPopup(stats, self)
        popup.exec()

    def calculer_pourcentage_lignes_incompletes(self, df) -> float:
        try:
            # Assure-toi qu'on a bien un DataFrame Polars
            if not isinstance(df, pl.DataFrame):
                if hasattr(df, "to_pandas"):  # LazyFrame
                    df = df.collect()
                else:  # pandas
                    df = pl.from_pandas(df)

            if df.height == 0:
                return 0.0

            # Création des masques pour détecter les valeurs nulles ou vides
            masques = [
                (pl.col(col).is_null() | pl.col(col).cast(pl.Utf8).str.strip_chars().eq(""))
                for col in df.columns
            ]

            lignes_incompletes = df.select(pl.any_horizontal(masques)).to_series()
            pourcentage = round((lignes_incompletes.sum() / df.height) * 100, 2)
            return pourcentage

        except Exception as e:
            print(f"Erreur dans calcul des lignes incomplètes : {e}")
            return 0.0

    def detecter_colonnes_dupliquees(self, df) -> tuple[float, list]:
        try:
            colonnes = df.columns
        except Exception:
            return 0.0, []


        counts = Counter(colonnes)
        doublons = [col for col, count in counts.items() if count > 1]

        if len(colonnes) > 0:
            pourcentage = round((len(doublons) / len(colonnes)) * 100, 2)
        else:
            pourcentage = 0.0

        return pourcentage, doublons

    def afficher_popup_doublons(self):
        if not hasattr(self, 'apercu_dataframe') or self.apercu_dataframe is None:
            QMessageBox.warning(self, "Erreur", "Aucune donnée chargée.")
            return

        try:
            df = self.apercu_dataframe
            if not isinstance(df, pl.DataFrame):
                QMessageBox.critical(self, "Erreur", "Les données ne sont pas un DataFrame valide.")
                return

            colonnes_doublons = []

            for col in df.columns:
                try:
                    series = df[col]
                    if series.dtype in (pl.List, pl.Struct, pl.Object):
                        continue

                    counts_df = series.value_counts().filter(pl.col("count") > 1)
                    if counts_df.height > 0:
                        colonnes_doublons.append(col)

                except Exception as e:
                    print(f"Erreur pour la colonne {col} : {e}")

            if not colonnes_doublons:
                QMessageBox.information(self, "Aucun doublon", "Aucune colonne avec des doublons détectés.")
                return

            # Étape 1 : Sélection de la colonne
            dialog_select = QDialog(self)
            dialog_select.setWindowTitle("Choisir une colonne")
            layout_select = QVBoxLayout(dialog_select)
            layout_select.addWidget(QLabel("Sélectionnez une colonne contenant des doublons :"))

            combo = QComboBox()
            combo.addItems(colonnes_doublons)
            layout_select.addWidget(combo)

            btn_ok = QPushButton("Afficher les doublons")
            layout_select.addWidget(btn_ok)
            btn_ok.clicked.connect(dialog_select.accept)

            if not dialog_select.exec():
                return  # Annulé

            colonne_choisie = combo.currentText()

            # Étape 2 : Affichage des doublons pour cette colonne
            try:
                result_df = df[colonne_choisie].value_counts().filter(pl.col("count") > 1).sort("count",
                                                                                                descending=True)
                valeurs = [(row[0], row[1]) for row in result_df.iter_rows()]

                popup = QDialog(self)
                popup.setWindowTitle(f"Doublons - {colonne_choisie}")
                popup.setMinimumSize(600, 400)
                layout = QVBoxLayout(popup)

                label = QLabel(f"<b>Colonne :</b> {colonne_choisie}")
                label.setWordWrap(True)
                layout.addWidget(label)

                table = QTableWidget(len(valeurs), 2)
                table.setHorizontalHeaderLabels(["Valeur", "Occurrences"])
                table.verticalHeader().setVisible(False)
                table.setEditTriggers(QTableWidget.NoEditTriggers)
                table.setAlternatingRowColors(True)

                for i, (val, count) in enumerate(valeurs):
                    valeur_str = str(val) if val is not None else "(null)"
                    table.setItem(i, 0, QTableWidgetItem(valeur_str))
                    table.setItem(i, 1, QTableWidgetItem(str(count)))

                table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
                layout.addWidget(table)

                popup.exec()

            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur pour la colonne sélectionnée : {e}")

        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'affichage des doublons :\n{e}")

    def afficher_cellule_complete(self, valeur: str):
        dialog = QDialog(self)
        dialog.setWindowTitle("Contenu complet")
        layout = QVBoxLayout(dialog)

        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setPlainText(valeur)
        layout.addWidget(text_edit)

        dialog.resize(600, 300)
        dialog.exec()
