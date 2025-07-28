import json
import polars as pl
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableView, QFileDialog,
    QLabel, QHBoxLayout, QFrame, QScrollArea, QSizePolicy
)


from Delegate.ComplexFieldDelegate import ComplexFieldDelegate
from Models.FilteredData import FilteredData
from Utils.ColumnSelectionDialog import ColumnSelectionDialog
from Utils.ComplexViewerDialog import ComplexViewerDialog
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.Load_Qss import load_qss
from Utils.Show_Message import show_message
from Utils.decode_json_columns import decode_json_columns

import json
import polars as pl
import json
import polars as pl

def safe_json_convert(val):
    """Convertit un objet complexe ou Polars (List/Struct) en chaîne lisible."""
    try:
        if val is None:
            return "None"

        if isinstance(val, pl.Series):
            return json.dumps(val.to_list(), ensure_ascii=False)

        if isinstance(val, dict):
            return json.dumps({k: safe_json_convert(v) for k, v in val.items()}, ensure_ascii=False)

        if isinstance(val, list):
            return json.dumps([safe_json_convert(v) for v in val], ensure_ascii=False)

        if hasattr(val, "struct_field_names"):
            return json.dumps({k: safe_json_convert(getattr(val, k)) for k in val.struct_field_names()}, ensure_ascii=False)

        if hasattr(val, "to_list"):
            return json.dumps(val.to_list(), ensure_ascii=False)

        if hasattr(val, "__iter__") and not isinstance(val, str):
            return json.dumps(list(val), ensure_ascii=False)

        return str(val)

    except Exception as e:
        return f"<erreur: {e}>"

def nettoyer_dataframe(df: pl.DataFrame) -> pl.DataFrame:
    """Applique safe_json_convert à chaque cellule du DataFrame pour affichage dans QTableView."""
    for col in df.columns:
        try:
            if df[col].dtype in (pl.Struct, pl.List):
                df = df.with_columns(pl.col(col).apply(safe_json_convert).alias(col))
            else:
                df = df.with_columns(pl.col(col).map_elements(safe_json_convert).alias(col))
        except Exception as e:
            print(f"Erreur dans la conversion de {col} : {e}")
    return df



class VisualisationView(QWidget):
    def __init__(self):
        super().__init__()
        self.title_style = load_qss("Title.qss")
        self._colonnes_visibles = []
        self.model = None
        self.setup_styles()
        self.setup_ui()

    def setup_styles(self):
        """Configuration des styles"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)

    def setup_ui(self):
        """Configuration de l'interface utilisateur"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(20)

        # En-tête
        header_section = self.create_header_section()
        main_layout.addWidget(header_section)

        # Section de contrôles
        controls_section = self.create_controls_section()
        main_layout.addWidget(controls_section)

        # Section table
        table_section = self.create_table_section()
        main_layout.addWidget(table_section)

        self.setLayout(main_layout)

    def create_header_section(self):
        """Crée la section d'en-tête avec titre et sous-titre"""
        header_container = QWidget()
        header_container.setStyleSheet("background-color: white;")
        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)

        # Titre principal
        title = create_title("Visualisation des Données")
        title.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 28px;
                font-weight: bold;
                background-color: transparent;
                padding: 0px;
            }
        """)

        # Sous-titre
        subtitle = create_subtitle("Exploration et analyse des données")
        subtitle.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 16px;
                font-weight: normal;
                background-color: transparent;
                padding: 0px;
            }
        """)

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        header_container.setLayout(header_layout)

        return header_container

    def create_controls_section(self):
        """Crée la section des contrôles avec style moderne"""
        controls_frame = QFrame()
        controls_frame.setObjectName("controlsFrame")
        controls_frame.setStyleSheet("""
            QFrame#controlsFrame {
                background-color: #ffffff;
                border: 1px solid #e9ecef;
                border-radius: 12px;
                padding: 15px;
            }
        """)

        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(20, 15, 20, 15)
        controls_layout.setSpacing(15)

        # Statistiques des données
        self.create_data_stats_section(controls_layout)

        # Spacer pour pousser les boutons à droite
        controls_layout.addStretch()

        # Boutons d'action
        self.create_action_buttons(controls_layout)

        controls_frame.setLayout(controls_layout)
        return controls_frame

    def create_data_stats_section(self, parent_layout):
        """Crée la section des statistiques des données"""
        stats_container = QWidget()
        stats_layout = QVBoxLayout()
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(5)

        # Titre des stats
        stats_title = QLabel("Statistiques")
        stats_container.setStyleSheet("background-color: white;")
        stats_title.setStyleSheet("""
            QLabel {
                color: #495057;
                font-size: 12px;
                font-weight: bold;
                background-color: transparent;
            }
        """)

        # Compteur de lignes
        self.label_count = QLabel("Nombre de lignes : 0")
        self.label_count.setStyleSheet("""
            QLabel {
                color: #2196f3;
                font-size: 14px;
                font-weight: 600;
                background-color: transparent;
            }
        """)

        # Compteur de colonnes visibles
        self.label_columns = QLabel("Colonnes visibles : 0")
        self.label_columns.setStyleSheet("""
            QLabel {
                color: #28a745;
                font-size: 12px;
                background-color: transparent;
            }
        """)

        stats_layout.addWidget(stats_title)
        stats_layout.addWidget(self.label_count)
        stats_layout.addWidget(self.label_columns)

        stats_container.setLayout(stats_layout)
        parent_layout.addWidget(stats_container)

    def create_action_buttons(self, parent_layout):
        """Crée les boutons d'action avec style moderne"""
        buttons_container = QWidget()
        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(10)

        # Bouton de sélection des colonnes
        self.btn_colonnes = cree_button("📋 Sélectionner Colonnes", None, 180, 35)
        self.btn_colonnes.setStyleSheet(self.get_button_style("primary"))
        self.btn_colonnes.clicked.connect(self.ouvrir_selection_colonnes)

        # Bouton d'export
        self.btn_export = cree_button("💾 Exporter", None, 120, 35)
        self.btn_export.setStyleSheet(self.get_button_style("success"))
        self.btn_export.clicked.connect(self.exporter_fichier)



        buttons_layout.addWidget(self.btn_colonnes)

        buttons_layout.addWidget(self.btn_export)

        buttons_container.setLayout(buttons_layout)
        parent_layout.addWidget(buttons_container)

    def get_button_style(self, button_type="default"):
        """Retourne les styles CSS pour les boutons selon leur type"""
        base_style = """
        QPushButton {
            border: none;
            border-radius: 8px;
            padding: 8px 16px;
            font-size: 13px;
            font-weight: 600;
            color: white;
        }
        QPushButton:pressed {
            transform: scale(0.98);
        }
        """

        if button_type == "primary":
            return base_style + """
            QPushButton {
                background-color: #2196f3;
            }
            QPushButton:hover {
                background-color: #1976d2;
            }
            """
        elif button_type == "success":
            return base_style + """
            QPushButton {
                background-color: #28a745;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            """
        elif button_type == "secondary":
            return base_style + """
            QPushButton {
                background-color: #6c757d;
            }
            QPushButton:hover {
                background-color: #545b62;
            }
            """
        else:
            return base_style + """
            QPushButton {
                background-color: #007bff;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            """

    def create_table_section(self):
        """Crée la section de la table avec style moderne"""
        table_frame = QFrame()
        table_frame.setObjectName("tableFrame")
        table_frame.setStyleSheet("""
            QFrame#tableFrame {
                background-color: #ffffff;
                border: 1px solid #e9ecef;
                border-radius: 12px;
            }
        """)

        table_layout = QVBoxLayout()
        table_layout.setContentsMargins(15, 15, 15, 15)

        # En-tête de la table
        table_header = QLabel("📊 Données")
        table_header.setStyleSheet("""
            QLabel {
                color: #495057;
                font-size: 16px;
                font-weight: bold;
                background-color: transparent;
                padding: 10px 5px;
            }
        """)

        # Table
        self.table = QTableView()
        self.setup_table_style()
        self.table.doubleClicked.connect(self.on_cell_double_clicked)
        self.table.setItemDelegate(ComplexFieldDelegate())

        table_layout.addWidget(table_header)
        table_layout.addWidget(self.table)

        table_frame.setLayout(table_layout)
        return table_frame

    def setup_table_style(self):
        """Configure le style de la table"""
        self.table.setStyleSheet("""
            QTableView {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                gridline-color: #e9ecef;
                selection-background-color: #e3f2fd;
                selection-color: #1976d2;
                font-size: 12px;
            }

            QTableView::item {
                padding: 8px;
                border-bottom: 1px solid #f8f9fa;
            }

            QTableView::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
            }

            QTableView::item:hover {
                background-color: #f8f9fa;
            }

            QHeaderView::section {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                padding: 10px 8px;
                font-weight: bold;
                color: #495057;
                font-size: 12px;
            }

            QHeaderView::section:hover {
                background-color: #e9ecef;
            }
        """)

        # Configuration de la table
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)

    def refresh_table(self):
        """Actualise l'affichage de la table"""
        if self.model is not None:
            self.table.resizeColumnsToContents()
            self.table.resizeRowsToContents()
            self.update_stats()

    def update_stats(self):
        """Met à jour les statistiques affichées"""
        if self.model is not None:
            row_count = self.model.row_count()
            visible_columns = len(self._colonnes_visibles)
            total_columns = len(self.model.get_columns())

            self.label_count.setText(f"Nombre de lignes : {row_count:,}")
            self.label_columns.setText(f"Colonnes visibles : {visible_columns}/{total_columns}")
        else:
            self.label_count.setText("Nombre de lignes : 0")
            self.label_columns.setText("Colonnes visibles : 0/0")

    def afficher_resultat(self, df, colonnes=None):
        """Affiche les résultats dans la table"""
        self._colonnes_visibles = colonnes or df.columns

        # Convertir toutes les colonnes en chaînes lisibles
        for col in df.columns:
            try:
                df = df.with_columns(
                    pl.col(col).map_elements(safe_json_convert, return_dtype=pl.Utf8).alias(col)
                )
            except Exception as e:
                print(f"Erreur conversion colonne {col} : {e}")

        if self.model is None:
            self.model = FilteredData(df)
            self.table.setModel(self.model)
        else:
            self.model.update_data(df)

        for i, col_name in enumerate(self.model.get_columns()):
            hide = col_name not in self._colonnes_visibles
            self.table.setColumnHidden(i, hide)

        self.update_stats()
        self.refresh_table()

    def ouvrir_selection_colonnes(self):
        """Ouvre le dialogue de sélection des colonnes"""
        if self.model is None:
            show_message("Aucune donnée", "Aucune donnée disponible pour la sélection de colonnes.", parent=self)
            return

        all_columns = self.model.get_columns()
        colonnes_visibles = self._colonnes_visibles or all_columns

        dialog = ColumnSelectionDialog(all_columns, colonnes_visibles)
        if dialog.exec():
            self.mettre_a_jour_colonnes_visibles(dialog.selected_columns)

    def mettre_a_jour_colonnes_visibles(self, colonnes_visibles):
        """Met à jour les colonnes visibles"""
        self._colonnes_visibles = colonnes_visibles

        if self.model is None:
            return

        for i, col_name in enumerate(self.model.get_columns()):
            hide = col_name not in self._colonnes_visibles
            self.table.setColumnHidden(i, hide)

        self.update_stats()
        self.refresh_table()

    def exporter_fichier(self):
        """Exporte les données dans un fichier"""
        if self.model is None or self.model.is_empty():
            show_message("Aucun résultat", "Aucune donnée à exporter.", parent=self)
            return

        colonnes = self._colonnes_visibles or self.model.get_columns()
        df_a_exporter = self.model.Selected_Data(colonnes)

        chemin, _ = QFileDialog.getSaveFileName(
            self,
            "Enregistrer sous...",
            "",
            "Excel (*.xlsx);;JSON (*.json);;NDJSON (*.ndjson);;CSV (*.csv)"
        )

        if not chemin:
            return

        try:
            if chemin.endswith(".json"):
                df_a_exporter.write_json(chemin, pretty=True)

            elif chemin.endswith(".ndjson"):
                colonnes_complexes = []
                for col in df_a_exporter.columns:
                    if df_a_exporter[col].dtype == pl.Utf8:
                        try:
                            first = df_a_exporter[col].drop_nulls()[0]
                            if isinstance(first, str) and first.strip().startswith(("{", "[")):
                                colonnes_complexes.append(col)
                        except:
                            continue
                df_clean = decode_json_columns(df_a_exporter, colonnes_complexes)
                df_clean.write_ndjson(chemin)

            elif chemin.endswith(".xlsx"):
                df_a_exporter.write_excel(chemin)

            elif chemin.endswith(".csv"):
                df_a_exporter.write_csv(chemin)

            else:
                show_message("Format invalide", "Extension non reconnue.", parent=self)
                return

            show_message("Succès", f"Fichier exporté avec succès :\n{chemin}", parent=self)

        except Exception as e:
            show_message("Erreur d'export", str(e), parent=self)

    def on_cell_double_clicked(self, index):
        """Gère le double-clic sur une cellule"""
        value = index.data()
        try:
            if hasattr(value, 'to_list'):
                value = value.to_list()
            elif isinstance(value, str) and value.strip().startswith(("{", "[")):
                value = json.loads(value)
        except Exception:
            pass

        dialog = ComplexViewerDialog(value, self)
        dialog.exec()