from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableView, QFileDialog, QLabel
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

        self.table = QTableView()
        self.table.doubleClicked.connect(self.on_cell_double_clicked)
        self.table.setItemDelegate(ComplexFieldDelegate())

        layout.addWidget(self.table)

        self.setLayout(layout)

    def afficher_resultat(self, df, colonnes=None):
        self._df = df
        if colonnes:
            self._df_visible = df.select(colonnes)
        else:
            self._df_visible = df
        model = FilteredData(self._df_visible)
        self.table.setModel(model)

        self.table.resizeRowsToContents()
        self.table.resizeColumnsToContents()


        self.label_count.setText(f"Nombre de lignes : {self._df_visible.height}")

    def ouvrir_selection_colonnes(self):
        if self._df is None:
            return

        colonnes = self._df.columns
        colonnes_visibles = getattr(self, "_colonnes_visibles", colonnes)

        dialog = ColumnSelectionDialog(colonnes, colonnes_visibles)
        if dialog.exec():
            self._colonnes_visibles = dialog.selected_columns
            self.afficher_resultat(self._df, colonnes=dialog.selected_columns)

    def exporter_fichier(self):
        if self._df_visible is None or self._df_visible.is_empty():
            show_message("Aucun résultat", "Aucune donnée à exporter.", parent=self)
            return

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
                self._df_visible.write_json(chemin, pretty=True)
            elif chemin.endswith(".ndjson"):
                colonnes_complexes = [
                    col for col in self._df_visible.columns
                    if self._df_visible[col].dtype == pl.Utf8
                       and self._df_visible.select(pl.col(col).str.contains(r"^\s*\{").fill_null(False))[0, 0]
                ]

                df_clean = decode_json_columns(self._df_visible, colonnes_complexes)
                df_clean.write_ndjson(chemin)

            elif chemin.endswith(".xlsx"):
                self._df_visible.write_excel(chemin)
            elif chemin.endswith(".csv"):
                self._df_visible.write_csv(chemin)

            else:
                show_message("Format invalide", "Extension non reconnue.", parent=self)
                return

            show_message("Succès", f"Fichier exporté avec succès :\n{chemin}", parent=self)

        except Exception as e:
            show_message("Erreur d'export", str(e), parent=self)

    def on_cell_double_clicked(self, index):
        value = index.data()
        dialog = ComplexViewerDialog(value, self)
        dialog.exec()



    

