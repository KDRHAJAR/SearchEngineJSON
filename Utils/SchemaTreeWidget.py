from PySide6.QtGui import QPainter, QPen, QBrush, QColor, Qt, QFont
from PySide6.QtWidgets import QWidget


class SchemaTreeWidget(QWidget):
    """Widget personnalisé pour afficher un arbre schématique graphique"""

    def __init__(self, schema_data, parent=None):
        super().__init__(parent)
        self.schema_data = schema_data
        print("[SchemaTreeWidget] Schéma reçu :", self.schema_data)
        self.setMinimumSize(400, 300)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        node_pen = QPen(Qt.GlobalColor.black, 2)
        node_brush = QBrush(QColor(173, 216, 230))  # lightBlue
        #connection_pen = QPen(Qt.GlobalColor.darkGray, 1)

        painter.setPen(node_pen)
        painter.setBrush(node_brush)

        self.draw_schema_tree(painter)

    def draw_schema_tree(self, painter):
        width = self.width()
        height = self.height()

        root_x, root_y = width // 2, 50
        root_width, root_height = 120, 40

        painter.drawRoundedRect(root_x - root_width // 2, root_y - root_height // 2,
                                root_width, root_height, 5, 5)

        painter.setPen(QPen(Qt.GlobalColor.black))
        painter.setFont(QFont("Arial", 10, QFont.Weight.Bold))

        schema_name = self.schema_data.get("id", "Schéma")
        painter.drawText(root_x - root_width // 2, root_y - root_height // 2,
                         root_width, root_height, Qt.AlignmentFlag.AlignCenter, schema_name)

        self.draw_child_nodes(painter, root_x, root_y + root_height // 2 + 30, width, height)

    def draw_child_nodes(self, painter, parent_x, start_y, width, height):
        properties = self.schema_data.get("schéma", {})
        required_fields = self.schema_data.get("required", [])

        if not properties:
            return

        node_width, node_height = 100, 30
        spacing_x = 140
        spacing_y = 80

        nodes_per_row = min(len(properties), 3)
        start_x = parent_x - (nodes_per_row - 1) * spacing_x // 2

        current_x = start_x
        current_y = start_y
        col_count = 0

        for i, (prop_name, prop_info) in enumerate(properties.items()):
            painter.setPen(QPen(Qt.GlobalColor.darkGray, 1))
            painter.drawLine(parent_x, start_y - 30, current_x, current_y - node_height // 2)

            if prop_name in required_fields:
                painter.setBrush(QBrush(QColor(240, 128, 128)))  # lightCoral
            else:
                painter.setBrush(QBrush(QColor(144, 238, 144)))  # lightGreen

            painter.setPen(QPen(Qt.GlobalColor.black, 2))
            painter.drawRoundedRect(current_x - node_width // 2, current_y - node_height // 2,
                                    node_width, node_height, 3, 3)

            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.setFont(QFont("Arial", 8))

            display_name = prop_name[:12] + "..." if len(prop_name) > 12 else prop_name
            painter.drawText(current_x - node_width // 2, current_y - node_height // 2,
                             node_width, node_height, Qt.AlignmentFlag.AlignCenter, display_name)

            # Gérer type même si c’est une chaîne (par ex. Struct(...))
            if isinstance(prop_info, dict):
                prop_type = prop_info.get("type", "")
            else:
                prop_type = prop_info

            if prop_type:
                painter.setFont(QFont("Arial", 6))
                painter.setPen(QPen(Qt.GlobalColor.darkGray))
                painter.drawText(current_x - node_width // 2, current_y + node_height // 2 + 2,
                                 node_width, 15, Qt.AlignmentFlag.AlignCenter, f"({prop_type})")

            col_count += 1
            if col_count >= nodes_per_row:
                col_count = 0
                current_x = start_x
                current_y += spacing_y
            else:
                current_x += spacing_x

    def draw_generic_nodes(self, painter, parent_x, start_y, width):
        generic_nodes = ["Propriété 1", "Propriété 2", "Propriété 3"]
        node_width, node_height = 100, 30
        spacing = 120

        start_x = parent_x - spacing

        for i, node_name in enumerate(generic_nodes):
            current_x = start_x + i * spacing

            painter.setPen(QPen(Qt.GlobalColor.darkGray, 1))
            painter.drawLine(parent_x, start_y - 30, current_x, start_y - node_height // 2)

            painter.setBrush(QBrush(QColor(255, 255, 224)))  # lightYellow
            painter.setPen(QPen(Qt.GlobalColor.black, 2))
            painter.drawRoundedRect(current_x - node_width // 2, start_y - node_height // 2,
                                    node_width, node_height, 3, 3)

            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.setFont(QFont("Arial", 8))
            painter.drawText(current_x - node_width // 2, start_y - node_height // 2,
                             node_width, node_height, Qt.AlignmentFlag.AlignCenter, node_name)
