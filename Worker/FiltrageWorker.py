import time

from PySide6.QtCore import QObject, Signal, QRunnable
from Utils.moteur_filtrage import moteur_filtrage

class FiltrageSignals(QObject):
    finished = Signal(object)
    error = Signal(str)

class FiltrageWorker(QRunnable):
    def __init__(self, ndjson_files, filtres, schema_override=None, expr=None):  # <-- expr ajouté
        super().__init__()
        self.ndjson_files = ndjson_files
        self.filtres = filtres
        self.schema_override = schema_override
        self.expr = expr  # <-- stocker
        self.signals = FiltrageSignals()

    def run(self):
        try:
            timestart = time.time()

            df = moteur_filtrage(
                self.ndjson_files,
                self.filtres,
                schema_override=self.schema_override,
                expr=self.expr,                     # <-- passer à moteur_filtrage
            )
            print(f"le temps d'execution est :{time.time() - timestart}")
            self.signals.finished.emit(df)
        except Exception as e:
            self.signals.error.emit(str(e))
