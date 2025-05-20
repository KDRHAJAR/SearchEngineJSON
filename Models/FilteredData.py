
import polars as pl
from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex

class FilteredData(QAbstractTableModel):
    def __init__(self, df, parent=None):
        super().__init__(parent)
        self._df = df

    def rowCount(self, parent=QModelIndex()):
        if self._df is None:
            return 0
        return self._df.height

    def columnCount(self, parent=QModelIndex()):
        if self._df is None:
            return 0
        return len(self._df.columns)

    def data(self, index, role=Qt.DisplayRole):
        if self._df is None or not index.isValid():
            return None
        if role == Qt.DisplayRole and index.isValid():
            col_name = self._df.columns[index.column()]
            val = self._df.get_column(col_name)[index.row()]
            return str(val)
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                return self._df.columns[section]
            else:
                return str(section)
        return None

    def update_data(self, df: pl.DataFrame):
        self._df = df
        #self.layoutChanged.emit()
        #beginresetmodel
