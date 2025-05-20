import json

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableView, QFileDialog, QLabel, QHBoxLayout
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
import polars as pl

class VisualisationView(QWidget):
    def __init__(self):
        super().__init__()
        self.title_style = load_qss("Title.qss")
        self._df = None
        self._colonnes_visibles = []
        self.model = None

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.addWidget(create_title("Visualisation"))
        layout.addSpacing(5)
        layout.addWidget(create_subtitle("Data"))
        layout.addSpacing(20)

        btn_colonnes = cree_button("Select Columns", None, 120, 24)
        btn_colonnes.clicked.connect(self.ouvrir_selection_colonnes)
        layout.addWidget(btn_colonnes)

        btn_export = cree_button("Save", None, 100, 24)
        btn_export.clicked.connect(self.exporter_fichier)
        layout.addWidget(btn_export)

        self.label_count = QLabel("Nombre de lignes : 0")
        layout.addWidget(self.label_count)
        layout.addSpacing(20)
        layout.addWidget(self.create_table())

        self.setLayout(layout)

    def create_table(self):
        container = QWidget()
        layout_table = QHBoxLayout(container)

        self.table = QTableView()
        self.table.doubleClicked.connect(self.on_cell_double_clicked)
        self.table.setItemDelegate(ComplexFieldDelegate())

        layout_table.addWidget(self.table)

        return container

    def afficher_resultat(self, df, colonnes=None):
        self._df = df
        self._colonnes_visibles = colonnes or df.columns

        if self.model is None:
            self.model = FilteredData(df)
            self.table.setModel(self.model)
        else:
            self.model.update_data(df)

        for i, col_name in enumerate(df.columns):
            hide = col_name not in self._colonnes_visibles
            self.table.setColumnHidden(i, hide)

        self.label_count.setText(f"Nombre de lignes : {df.height}")


        self.table.resizeRowsToContents()

    def ouvrir_selection_colonnes(self):
        if self.model is None or self.model._df is None:
            return

        all_columns = self.model._df.columns
        colonnes_visibles = self._colonnes_visibles or all_columns

        dialog = ColumnSelectionDialog(all_columns, colonnes_visibles)
        if dialog.exec():
            self.mettre_a_jour_colonnes_visibles(dialog.selected_columns)

    def mettre_a_jour_colonnes_visibles(self, colonnes_visibles):
        self._colonnes_visibles = colonnes_visibles

        if self.model is None or self.model._df is None:
            return

        all_columns = self.model._df.columns
        for i, col_name in enumerate(all_columns):
            hide = col_name not in self._colonnes_visibles
            self.table.setColumnHidden(i, hide)
        self.table.resizeRowsToContents()

    def exporter_fichier(self):
        if self._df is None or self._df.is_empty():
            show_message("Aucun résultat", "Aucune donnée à exporter.", parent=self)
            return

        # ✅ Ne garder que les colonnes visibles
        colonnes = self._colonnes_visibles or self._df.columns
        df_a_exporter = self._df.select(colonnes)
        print("creation →", self._df["creation"].dtype)
        print("modification →", self._df["modification"].dtype)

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

                # ✅ Détection automatique des colonnes JSON encodées

                colonnes_complexes = []

                for col in df_a_exporter.columns:

                    if df_a_exporter[col].dtype == pl.Utf8:

                        try:

                            first = df_a_exporter[col].drop_nulls()[0]

                            if isinstance(first, str) and first.strip().startswith(("{", "[")):
                                colonnes_complexes.append(col)

                        except:

                            continue

                # ✅ Décodage structuré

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

    import json

    def on_cell_double_clicked(self, index):
        value = index.data()

        # ✅ Tenter de parser les données (car index.data() est une string encodée en JSON)
        try:
            if isinstance(value, str) and value.strip().startswith(("{", "[")):
                value = json.loads(value)
        except Exception:
            pass  # laisse tel quel si non décodable

        dialog = ComplexViewerDialog(value, self)
        dialog.exec()





