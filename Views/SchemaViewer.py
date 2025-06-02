from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QIcon, QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QGridLayout, QDialog, QDialogButtonBox, QTreeWidget, QTreeWidgetItem,
    QSplitter, QToolButton
)
import os

from Config.CheminIcons import icons_path
from Utils.Create_subtitle import create_subtitle
from Utils.Create_title import create_title
from Utils.SchemaTreeWidget import SchemaTreeWidget


class SchemaViewer(QWidget):
    retour_demande = Signal()

    def __init__(self, schemas: list):
        super().__init__()
        self.schemas = schemas
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(create_title("Schéma"))
        main_layout.addWidget(create_subtitle("Visualisation des arbres de schéma"))
        main_layout.addSpacing(2)
        main_layout.addWidget(self.create_content())
        main_layout.addWidget(self.create_back_button(), alignment=Qt.AlignmentFlag.AlignCenter)

    def create_content(self):
        content_widget = QWidget()
        self.grid_layout = QGridLayout(content_widget)
        self.grid_layout.setSpacing(30)
        self.populate_grid()
        return content_widget

    def create_back_button(self):
        retour_button = QPushButton("Retour")
        retour_button.clicked.connect(self.retour_demande.emit)
        return retour_button

    def populate_grid(self):
        icon_paths = [
            os.path.join(icons_path, "schema_orange.svg"),
            os.path.join(icons_path, "schema_jaune.svg"),
            os.path.join(icons_path, "schema_vert.svg"),
            os.path.join(icons_path, "schema_bleu.svg"),
        ]

        self.clear_grid()

        for i, schema in enumerate(self.schemas):
            icon_path = icon_paths[i % len(icon_paths)]

            schema_widget = QWidget()
            card_layout = QVBoxLayout(schema_widget)

            icon_button = QToolButton()
            icon_button.setIcon(QIcon(icon_path))
            icon_button.setIconSize(QSize(64, 64))
            icon_button.setToolButtonStyle(Qt.ToolButtonIconOnly)
            icon_button.setStyleSheet("border: none;")
            icon_button.setCursor(Qt.PointingHandCursor)

            # Utiliser une lambda avec une valeur par défaut correcte
            icon_button.clicked.connect(lambda _, s=schema: self.show_schema_tree_popup(s))

            label = QLabel(schema.get("id", f"Schéma {i + 1}"))
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            card_layout.addWidget(icon_button, alignment=Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(label)

            row, col = divmod(i, 4)
            self.grid_layout.addWidget(schema_widget, row, col)

    def show_schema_tree_popup(self, schema_data):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Arbre schématique - {schema_data.get('id', 'Schéma')}")
        dialog.resize(800, 600)

        layout = QVBoxLayout(dialog)

        title_label = QLabel(f"Schéma : {schema_data.get('id', 'Sans nom')}")
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Passage correct des données du schéma
        tree_widget = SchemaTreeWidget(schema_data)
        tree_widget.setStyleSheet("background-color: white; border: 1px solid gray;")
        splitter.addWidget(tree_widget)

        text_tree = self.create_text_tree(schema_data)
        splitter.addWidget(text_tree)
        splitter.setSizes([560, 240])

        layout.addWidget(splitter)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        dialog.exec()

    def create_text_tree(self, schema_data):
        tree_widget = QTreeWidget()
        tree_widget.setHeaderLabel("Structure du schéma")

        root_item = QTreeWidgetItem([schema_data.get("id", "Schéma")])
        tree_widget.addTopLevelItem(root_item)

        # Utilisation de la clé correcte : 'schéma'
        properties = schema_data.get("schéma", {})
        required_fields = schema_data.get("required", [])

        if properties:
            for prop_name, prop_info in properties.items():
                prop_type = prop_info.get("type", "unknown") if isinstance(prop_info, dict) else prop_info
                is_required = " (requis)" if prop_name in required_fields else ""
                prop_item = QTreeWidgetItem([f"{prop_name}: {prop_type}{is_required}"])
                root_item.addChild(prop_item)
        else:
            for i in range(1, 4):
                generic_item = QTreeWidgetItem([f"Propriété {i}"])
                root_item.addChild(generic_item)

        root_item.setExpanded(True)
        return tree_widget

    def clear_grid(self):
        while self.grid_layout.count():
            child = self.grid_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def update_schemas(self, schemas: list):
        self.schemas = schemas
        self.populate_grid()
