from PySide6.QtCore import QObject, QRunnable, Signal, Slot
import traceback
import tempfile
from pathlib import Path
import os
import polars as pl
from Utils.moteur_filtrage import convertir_json_vers_ndjson_streaming
from Utils.Detect_Columns import detect_global_schema

class ImportWorkerSignals(QObject):
    finished = Signal(list, list, list, dict, object)  # colonnes, ndjson_files, fichiers_valides, schemas, apercu
    error = Signal(str)

class ImportWorker(QRunnable):
    def __init__(self, selected_files, max_files, max_size):
        super().__init__()
        self.selected_files = selected_files
        self.max_files = max_files
        self.max_size = max_size
        self.signals = ImportWorkerSignals()

    @Slot()
    def run(self):
        try:
            fichiers_valides = []
            for f in self.selected_files:
                taille_mo = os.path.getsize(f) / (1024 * 1024)
                if taille_mo <= self.max_size:
                    fichiers_valides.append(f)
                if len(fichiers_valides) >= self.max_files:
                    break

            if not fichiers_valides:
                raise ValueError("Aucun fichier valide.")

            temp_ndjson_dir = Path(tempfile.gettempdir()) / "ndjson_temp"
            temp_ndjson_dir.mkdir(parents=True, exist_ok=True)

            ndjson_files = []
            for i, json_file in enumerate(fichiers_valides[:10]):
                ndjson_path = temp_ndjson_dir / f"converted_{i}.ndjson"
                success = convertir_json_vers_ndjson_streaming(json_file, str(ndjson_path))
                if success:
                    ndjson_files.append(str(ndjson_path))

            schemas = detect_global_schema(ndjson_files)
            colonnes = list(schemas.keys()) if isinstance(schemas, dict) else []

            df = pl.scan_ndjson(
                source=str(temp_ndjson_dir),
                batch_size=100_000,
                low_memory=False,
                ignore_errors=True
            ).collect()

            apercu = df.head(100) if not df.is_empty() else None

            self.signals.finished.emit(colonnes, ndjson_files, fichiers_valides, schemas, apercu)

        except Exception:
            self.signals.error.emit(traceback.format_exc())
