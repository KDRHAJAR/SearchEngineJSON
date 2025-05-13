from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableView, QFileDialog
)
from fpdf import FPDF

from Models.FilteredData import FilteredData
from Utils.ColumnSelectionDialog import ColumnSelectionDialog
from Utils.Create_Button import cree_button
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.Load_Qss import load_qss
from Utils.Show_Message import show_message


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

        layout.addSpacing(20)

        self.table = QTableView()
        layout.addWidget(self.table)

        self.setLayout(layout)

    def afficher_resultat(self, df, colonnes=None):
        self._df = df
        if colonnes:
            df = df.select(colonnes)
        model = FilteredData(df)
        self.table.setModel(model)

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
        if self._df is None or self._df.is_empty():
            show_message("Aucun résultat", "Aucune donnée à exporter.", parent=self)
            return

        chemin, _ = QFileDialog.getSaveFileName(
            self,
            "Enregistrer sous...",
            "",
            "Excel (*.xlsx);;JSON (*.json);;PDF (*.pdf)"
        )

        if not chemin:
            return

        try:
            if chemin.endswith(".json"):
                self._df.write_json(chemin, pretty=True)
            elif chemin.endswith(".xlsx"):
                self._df.write_excel(chemin)
            elif chemin.endswith(".pdf"):
                self.export_pdf(chemin)
            else:
                show_message("Format invalide", "Extension non reconnue.", parent=self)
                return

            show_message("Succès", f"Fichier exporté avec succès :\n{chemin}", parent=self)

        except Exception as e:
            show_message("Erreur d'export", str(e), parent=self)

    

    def export_pdf(self, chemin):
        try:
            dfp = self._df.to_pandas()

            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=10)

            col_widths = [40] * len(dfp.columns)
            row_height = 6

            # En-têtes
            for col in dfp.columns:
                pdf.cell(40, row_height, str(col), border=1)
            pdf.ln()

            # Données
            for _, row in dfp.iterrows():
                for item in row:
                    pdf.cell(40, row_height, str(item)[:40], border=1)  # tronque long texte
                pdf.ln()

            pdf.output(chemin)

        except Exception as e:
            raise RuntimeError("Erreur lors de l'export PDF : " + str(e))
