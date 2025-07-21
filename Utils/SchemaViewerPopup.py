from typing import List

from PySide6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton

class SchemaViewerPopup(QDialog):
    def __init__(self, column_list: List[str], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Schéma des colonnes")
        self.setMinimumSize(400, 300)

        layout = QVBoxLayout(self)

        self.column_list_widget = QListWidget()
        for col in column_list:
            QListWidgetItem(col, self.column_list_widget)

        layout.addWidget(self.column_list_widget)

        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
