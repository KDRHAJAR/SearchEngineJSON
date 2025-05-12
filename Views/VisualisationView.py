from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableView

from Models.FilteredData import FilteredData


class VisualisationView(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.table = QTableView()
        layout.addWidget(self.table)
        self.setLayout(layout)

    def afficher_resultat(self, dataframe_polars):
        model = FilteredData(dataframe_polars)
        self.table.setModel(model)
