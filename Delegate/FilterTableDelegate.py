import json

from PySide6.QtWidgets import QStyledItemDelegate, QComboBox, QLineEdit
from PySide6.QtCore import QEvent, QRect, QRegularExpression, Signal
from PySide6.QtGui import QIcon, Qt, QRegularExpressionValidator
import os

from Config.FilterConf.Filter_ComboBox_Values import *
from Config.FilterConf.Regularexpression import regex_Filter_Name


class FilterTableDelegate(QStyledItemDelegate):
    deleteRequested = Signal(int)  # Signal avec l'index de la ligne à supprimer

    def __init__(self, parent=None):
        super().__init__(parent)
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.icons_path = os.path.join(self.base_path, "../Resources", "icons")

    def editorEvent(self, event, model, option, index):
        if (
            event.type() == QEvent.Type.MouseButtonRelease
            and event.button() == Qt.MouseButton.LeftButton
            and index.column() == 5
        ):
            self.deleteRequested.emit(index.row())
            return True
        return False

    def paint(self, painter, option, index):
        if index.column() == 5:
            icon = QIcon(os.path.join(self.icons_path, "trash.svg"))
            icon_size = 25

            x = option.rect.left() + (option.rect.width()-icon_size)//12 # décalage à gauche
            y = option.rect.top() + (option.rect.height() - icon_size) // 2

            target_rect = QRect(x, y, icon_size, icon_size)
            icon.paint(painter, target_rect)
        else:
            super().paint(painter, option, index)


    def createEditor(self, parent, option, index):
        col = index.column()

        match col:
            case 0:
                combo = QComboBox(parent)
                combo.addItems(Lien)
                return combo
            case 1:  # nom
                combo = QComboBox(parent)
                model = index.model()
                colonnes = getattr(model, "colonnes_disponibles", [])
                combo.addItems(colonnes)
                return combo

            case 2:  # opération
                combo = QComboBox(parent)
                combo.addItems(Operation)
                return combo
            case 3:  # valeur (pas de contrôle)
                return QLineEdit(parent)
            case 4:  # On/Off
                combo = QComboBox(parent)
                combo.addItems(On_Off)
                return combo

    def displayText(self, value, locale):
        if isinstance(value, str):
            value = value.strip()
            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return f"[{len(parsed)} éléments]"
                elif isinstance(parsed, dict):
                    return f"{{{len(parsed)} clés}}"
            except Exception:
                pass

            if len(value) > 60:
                return value[:57] + "..."
            return value
        return str(value)







