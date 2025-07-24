import re

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt



class SchemaViewerPopup(QDialog):
    def __init__(self, schema_dict: dict[str, str], parent=None, title="Schéma des colonnes"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(400, 300)
        self.schema = schema_dict

        layout = QVBoxLayout(self)

        self.column_list_widget = QListWidget()
        self.column_list_widget.itemClicked.connect(self.on_item_clicked)

        # Afficher uniquement les noms des colonnes
        for col, type_str in self.schema.items():
            item = QListWidgetItem(col)
            item.setData(Qt.UserRole, (col, type_str))
            self.column_list_widget.addItem(item)

        layout.addWidget(self.column_list_widget)

        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)

    def on_item_clicked(self, item: QListWidgetItem):
        col, type_str = item.data(Qt.UserRole)
        cleaned = type_str.strip()

        # Nettoyage récursif des List(...)
        while cleaned.startswith("List(") and cleaned.endswith(")"):
            cleaned = cleaned[5:-1].strip()

        # Détection de Struct(...)
        struct_match = re.match(r"Struct\((\{.*\})\)", cleaned)
        if struct_match:
            struct_content = struct_match.group(1).strip()

            # On parse maintenant la chaîne {a: Int, b: String, ...}
            try:
                nested_items = self.parse_nested_schema(struct_content)

                nested_popup = SchemaViewerPopup(nested_items, self, title=f"Structure de '{col}'")
                nested_popup.exec()
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur lors de l'analyse de la structure : {e}")


    def parse_nested_schema(self, raw_str: str) -> dict[str, str]:
        result = {}
        stack = []
        current = ""
        key = ""
        value = ""
        inside_key = True
        in_string = False
        string_char = ""

        # Nettoyage global : retirer les accolades extérieures
        if raw_str.startswith("{") and raw_str.endswith("}"):
            raw_str = raw_str[1:-1].strip()

        i = 0
        while i < len(raw_str):
            c = raw_str[i]

            # Détection des débuts/fin de string
            if c in "'\"" and (i == 0 or raw_str[i - 1] != "\\"):
                if not in_string:
                    in_string = True
                    string_char = c
                elif string_char == c:
                    in_string = False

            if in_string:
                current += c
                i += 1
                continue

            if c == ":" and inside_key:
                key = current.strip().strip("'").strip('"')
                current = ""
                inside_key = False
            elif c == "," and not stack and not in_string:
                value = current.strip()
                if key:
                    result[key] = value
                key = ""
                current = ""
                inside_key = True
            else:
                if c in "({[":
                    stack.append(c)
                elif c in ")}]":
                    if stack:
                        stack.pop()
                current += c
            i += 1

        # Ajouter la dernière paire clé-valeur
        if key and current:
            result[key] = current.strip()

        return result


