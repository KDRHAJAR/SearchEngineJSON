import polars as pl
from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex

class FilteredData(QAbstractTableModel):
    def __init__(self, df: pl.DataFrame, parent=None):
        super().__init__(parent)
        self._df = df

    def rowCount(self, parent=QModelIndex()):
        return 0 if self._df is None else self._df.height

    def columnCount(self, parent=QModelIndex()):
        return 0 if self._df is None else len(self._df.columns)

    def data(self, index, role=Qt.DisplayRole):
        if self._df is None or not index.isValid():
            return None
        if role == Qt.DisplayRole:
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
        self.beginResetModel()
        self._df = df
        self.endResetModel()

    def Selected_Data(self, colonnes: list[str]) -> pl.DataFrame:
        return self._df.select(colonnes)

    def get_columns(self) -> list[str]:
        return self._df.columns if self._df is not None else []

    def is_empty(self) -> bool:
        return self._df is None or self._df.is_empty()

    def row_count(self) -> int:
        return self._df.height if self._df is not None else 0
