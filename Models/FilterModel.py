from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex


class FilterModel(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()

        self._headers = ["Lien", "Nom", "Opération", "Valeur", "On/Off", "Action"]
        self._data = data

    def rowCount(self, parent=None):
        return len(self._data) if self._data else 0

    def columnCount(self, parent=None):
        return len(self._headers) if self._headers else 0

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        if role ==Qt.ItemDataRole.ToolTipRole:
            return "toto"
        if role != Qt.ItemDataRole.DisplayRole and role != Qt.ItemDataRole.EditRole:
            return None

        row, col = index.row(), index.column()
        return str(self._data[row][col]) if col < 5 else ""

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self._headers[section]
        return None

    def flags(self, index):
        if not index.isValid():
            return Qt.ItemIsEnabled

        #  5  n’est pas éditable
        if index.column() == 5:
            return Qt.ItemIsEnabled | Qt.ItemIsSelectable

        return Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable

    def setData(self, index, value, role=Qt.EditRole):
        if role == Qt.EditRole:
            column = index.column()
            if column == 1:  # Colonne "Nom"
                if not isinstance(value, str):
                    return False  # Bloquer si ce n'est pas du texte

            # Si tu veux aussi valider "on_off", "operation", etc., tu peux ajouter d'autres conditions ici

            self._data[index.row()][index.column()] = value
            self.dataChanged.emit(index, index)
            return True
        return False

    def insertRows(self, position, rows=1, parent=QModelIndex()):
        self.beginInsertRows(parent, position, position + rows - 1)
        for _ in range(rows):
            # Nouvelle ligne vide (5 colonnes + colonne bouton vide)
            self._data.insert(position, ["", "", "", "", "", "",""])
        self.endInsertRows()
        return True




    def removeRows(self, row, count, parent=QModelIndex()):
        self.beginRemoveRows(parent, row, row + count - 1)
        for _ in range(count):
            self._data.pop(row)
        self.endRemoveRows()
        return True

    def get_all_data(self):
        donnees = []
        for row in self._data:
            donnees.append({
                "lien": row[0],
                "nom": row[1],
                "operation": row[2],
                "valeur": row[3],
                "on_off": row[4]
            })
        return donnees

    def clear(self):
        self.beginResetModel()
        self._data.clear()
        self.endResetModel()

    def set_available_columns(self, colonnes):
        self.colonnes_disponibles = colonnes
        if self.rowCount() > 0:
            self.dataChanged.emit(self.index(0, 1), self.index(self.rowCount() - 1, 1))







