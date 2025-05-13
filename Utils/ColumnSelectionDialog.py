from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton

class ColumnSelectionDialog(QDialog):
    def __init__(self, colonnes, colonnes_visibles):
        super().__init__()
        self.setWindowTitle("Sélectionner les colonnes")
        self.selected_columns = []

        layout = QVBoxLayout(self)
        self.list_widget = QListWidget()

        for col in colonnes:
            item = QListWidgetItem(col)
            item.setCheckState(Qt.Checked if col in colonnes_visibles else Qt.Unchecked)
            self.list_widget.addItem(item)

        layout.addWidget(self.list_widget)

        btn_ok = QPushButton("Valider")
        btn_ok.clicked.connect(self.valider)
        layout.addWidget(btn_ok)

    def valider(self):
        self.selected_columns = [
            self.list_widget.item(i).text()
            for i in range(self.list_widget.count())
            if self.list_widget.item(i).checkState() == Qt.Checked
        ]
        self.accept()
