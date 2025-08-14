# Worker/ConversionWorker.py
from PySide6.QtCore import QObject, Signal, QRunnable
from pathlib import Path
import polars as pl
from Utils.moteur_filtrage import convertir_json_vers_ndjson_streaming

class ConversionSignals(QObject):
    started = Signal(int)                       # total à convertir
    tick = Signal()                             # pour signaler qu'un fichier converti
    finished = Signal(list, object)      # (ndjson_files, schema)
    error = Signal(str)

class ConversionWorker(QRunnable):
    def __init__(self, files_to_convert: list[str], base_ndjson_files: list[str]):
        super().__init__()
        self.files_to_convert = files_to_convert
        self.base_ndjson_files = base_ndjson_files
        self.signals = ConversionSignals()

    def run(self):
        try:
            ndjson_files = list(self.base_ndjson_files)

            total = len(self.files_to_convert)
            if total > 0:
                self.signals.started.emit(total)

            for src in self.files_to_convert:
                nd = Path(src).with_suffix(".ndjson")
                ok = convertir_json_vers_ndjson_streaming(src, nd)
                if not ok:
                    self.signals.error.emit(f"Échec conversion: {Path(src).name}")
                    return
                ndjson_files.append(str(nd))
                self.signals.tick.emit()

            if not ndjson_files:
                self.signals.error.emit("Aucun fichier NDJSON utilisable.")
                return

            schema = pl.read_ndjson(ndjson_files[0]).schema
            print(f"schema from converdsion worker : {schema}")
            self.signals.finished.emit(ndjson_files, schema)
            print("ive finished conversion worker")

        except Exception as e:
            self.signals.error.emit(str(e))
