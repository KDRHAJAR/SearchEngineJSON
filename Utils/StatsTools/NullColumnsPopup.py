from PySide6.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QLabel
from PySide6.QtCore import Qt

class NullColumnsPopup(QDialog):
    def __init__(self, stats: list[tuple[str, float]], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Table des colonnes incomplètes")
        self.resize(500, 400)

        layout = QVBoxLayout(self)

        label = QLabel("Statistiques de complétion par colonne")
        layout.addWidget(label)

        table = QTableWidget(len(stats), 2)
        table.setHorizontalHeaderLabels(["Nom de la colonne", "Valeurs nulles (%)"])
        for row, (col, taux) in enumerate(stats):
            table.setItem(row, 0, QTableWidgetItem(col))
            table.setItem(row, 1, QTableWidgetItem(f"{100 - taux:.2f} %"))

        layout.addWidget(table)
