from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex
from PySide6.QtGui import QFont, QColor



class ImportModel(QAbstractTableModel):
    def __init__(self, data, headers=None):
        super().__init__()
        self._data = data              # données = liste de lignes
        self._headers = headers or []  # noms des colonnes

    def rowCount(self, parent=None):
        return len(self._data) if self._data else 0

    def columnCount(self, parent=None):
        return len(self._headers) if self._headers else 0




    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        row = index.row()
        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            return self._data[row][col]

        if role == Qt.ItemDataRole.FontRole:
            font = QFont("Inter", 9)
            # font.setBold(col == 1)
            return font

        if role == Qt.ItemDataRole.ForegroundRole:
            if col == 0:
                return QColor("#828282")  # gris pour ma colonne 0
            elif col == 1:
                return QColor("black")  # noir pour olonne 1

        if role == Qt.ItemDataRole.TextAlignmentRole:
            return Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter  # ✅ alignement à gauche horizontalement

        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Horizontal:
            return self._headers[section]

        if role == Qt.FontRole:
            font = QFont("Inter", 9)
            font.setBold(section == 1)
            return font

        if role == Qt.ForegroundRole:
            if section == 0:
                return QColor("#828282")
            elif section == 1:
                return QColor("black")

        return super().headerData(section, orientation, role)

    def flags(self, index):
        if index.isValid():
            return Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable

    def setData(self,index, value, role=Qt.EditRole) :
         if role==Qt.EditRole :
             self._data[index.row()][index.column()] = value
             self.dataChanged.emit(index, index)
             return True
         return False

    def insertRows(self, position, rows=1, parent=QModelIndex()):
        self.beginInsertRows(parent, position, position + rows - 1)
        for _ in range(rows):
            new_row = [""] * self.columnCount()  # Crée une ligne avec le bon nombre de colonnes
            self._data.insert(position, new_row)
        self.endInsertRows()
        return True

    def clear(self):
        self.beginResetModel()
        self._data.clear()
        self.endResetModel()

