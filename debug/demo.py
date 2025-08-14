# -*- coding: utf-8 -*-
import time
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot, QThread, Qt
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QProgressBar,
    QFileDialog, QMessageBox, QLabel, QHBoxLayout
)

from Utils.moteur_filtrage import convertir_json_vers_ndjson_streaming, moteur_filtrage


# ====== ⚠️ IMPORTANT : adapte cet import selon l’emplacement réel de tes fonctions ======
# from ton_module_utils import convertir_json_vers_ndjson_streaming, moteur_filtrage
# Pour la démo ici, je vais réimporter depuis le namespace global si tu colles tout dans un même fichier
# Sinon, remplace par : from Utils.moteur_filtrage import moteur_filtrage
#                      from Utils.moteur_filtrage import convertir_json_vers_ndjson_streaming


# -----------------------------
# ProgressBar cliquable
# -----------------------------
class ClickableProgressBar(QProgressBar):
    clicked = Signal()
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

# -----------------------------
# Worker pipeline
# -----------------------------
class PipelineWorker(QObject):
    progressChanged = Signal(int, str)   # (percent, text). percent = -1 => indéterminé
    modeChanged = Signal(bool)           # True => déterminé (0..100), False => indéterminé (0..0)
    phaseChanged = Signal(str)           # "conversion" | "filtrage" | "visualisation"
    finished = Signal()
    error = Signal(str)

    def __init__(self, json_files: list[str], filtres: list[dict] | None = None):
        super().__init__()
        self.json_files = json_files
        self.filtres = filtres or []  # tu peux brancher tes filtres réels ici
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    @Slot()
    def run(self):
        t0 = time.perf_counter()
        try:
            # -------- PHASE 1: CONVERSION (déterminée par fichier) --------
            self.phaseChanged.emit("conversion")
            self.modeChanged.emit(True)   # déterminé
            self.progressChanged.emit(0, "Conversion…")

            total = max(1, len(self.json_files))
            finished = 0
            for src in self.json_files:
                if self._cancelled:
                    return
                src_path = Path(src)
                if not src_path.exists():
                    self.error.emit(f"Fichier introuvable: {src}")
                    return
                dst_path = src_path.with_suffix(".ndjson")

                # Appel direct à TA fonction existante
                ok = convertir_json_vers_ndjson_streaming(str(src_path), str(dst_path))
                if not ok:
                    self.error.emit(f"Échec conversion: {src_path.name}")
                    return

                finished += 1
                percent = int(finished * 100 / total)
                self.progressChanged.emit(percent, f"Conversion… {percent}%")

            # -------- PHASE 2: FILTRAGE POLARS (indéterminée) --------
            self.phaseChanged.emit("filtrage")
            self.modeChanged.emit(False)  # indéterminé pendant collect()
            self.progressChanged.emit(-1, "Filtrage Polars…")

            # Appel direct à TA fonction de filtrage
            # (Ici, on passe les mêmes fichiers JSON; ta fonction s’occupe de (re)créer/relire les NDJSON)
            try:
                _df_res = moteur_filtrage(self.json_files, self.filtres)
            except Exception as e:
                self.error.emit(str(e))
                return

            # -------- PHASE 3: VISUALISATION (on finalise à 100%) --------
            self.phaseChanged.emit("visualisation")
            self.modeChanged.emit(True)   # re-déterminé
            self.progressChanged.emit(100, "Visualisation… 100%")

            self.finished.emit()

        except Exception as e:
            self.error.emit(str(e))
        finally:
            t1 = time.perf_counter()
            print(f"Pipeline fini en {t1 - t0:.2f}s")

# -----------------------------
# Fenêtre principale
# -----------------------------
class DemoWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Apply + Progress (adapté à ton projet)")
        self.setMinimumWidth(520)

        layout = QVBoxLayout(self)

        # Sélection de fichiers JSON (multi)
        row = QHBoxLayout()
        self.file_label = QLabel("Aucun fichier sélectionné")
        self.btn_choose = QPushButton("Choisir JSON…")
        self.btn_choose.clicked.connect(self.choose_files)
        row.addWidget(self.file_label, 1)
        row.addWidget(self.btn_choose)
        layout.addLayout(row)

        # Progress bar (cliquable)
        self.bar = ClickableProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        layout.addWidget(self.bar)

        # Bouton Apply
        self.btn_apply = QPushButton("Apply")
        self.btn_apply.clicked.connect(self.on_apply)
        layout.addWidget(self.btn_apply)

        # État courant
        self.current_phase = "idle"
        self.elapsed_start = None

        # Thread/worker
        self.thread = None
        self.worker = None

        # Click barre → popup d’état
        self.bar.clicked.connect(self.show_status_popup)

        self.json_files = []

    @Slot()
    def choose_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Choisir un/des JSON", "", "JSON (*.json);;Tous (*.*)"
        )
        if paths:
            self.json_files = paths
            # Affichage court : juste les noms
            names = ", ".join(Path(p).name for p in paths[:3])
            if len(paths) > 3:
                names += f" … (+{len(paths)-3})"
            self.file_label.setText(names)

    @Slot()
    def on_apply(self):
        if not self.json_files:
            QMessageBox.warning(self, "Fichiers manquants", "Choisis au moins un fichier JSON.")
            return

        # Reset UI
        self.btn_apply.setEnabled(False)
        self.set_determinate_mode(True)
        self.bar.setValue(0)
        self.bar.setFormat("Prêt…")
        self.current_phase = "idle"
        self.elapsed_start = time.perf_counter()

        # Lance le worker dans un thread
        self.thread = QThread(self)
        self.worker = PipelineWorker(self.json_files, filtres=[
            # ⬇️ tu peux injecter ici des filtres réels si tu veux
            # {"lien": "AND", "nom": "id", "operation": "gte", "valeur": "10", "on_off": "On"}
        ])
        self.worker.moveToThread(self.thread)

        # Connexions
        self.thread.started.connect(self.worker.run)
        self.worker.progressChanged.connect(self.on_progress)
        self.worker.modeChanged.connect(self.on_mode_changed)
        self.worker.phaseChanged.connect(self.on_phase_changed)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.finished.connect(self.thread.quit)
        self.worker.error.connect(self.thread.quit)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    @Slot(int, str)
    def on_progress(self, percent, text):
        if percent < 0:
            # indéterminé : le texte seul change
            self.bar.setFormat(text)
            return
        # déterminé
        if self.bar.maximum() == 0:
            self.set_determinate_mode(True)
        self.bar.setValue(percent)
        self.bar.setFormat(text)

    @Slot(bool)
    def on_mode_changed(self, determinate: bool):
        self.set_determinate_mode(determinate)

    @Slot(str)
    def on_phase_changed(self, phase):
        self.current_phase = phase
        if phase == "filtrage":
            self.set_determinate_mode(False)
            self.bar.setFormat("Filtrage Polars…")
        elif phase == "conversion":
            self.set_determinate_mode(True)
            self.bar.setFormat("Conversion…")
        elif phase == "visualisation":
            self.set_determinate_mode(True)
            self.bar.setFormat("Visualisation…")

    @Slot()
    def on_finished(self):
        self.set_determinate_mode(True)
        self.bar.setValue(100)
        self.btn_apply.setEnabled(True)
        elapsed = time.perf_counter() - self.elapsed_start if self.elapsed_start else 0
        QMessageBox.information(self, "Terminé", f"Traitement terminé en {elapsed:.2f}s.")

    @Slot(str)
    def on_error(self, msg):
        self.set_determinate_mode(True)
        self.btn_apply.setEnabled(True)
        QMessageBox.critical(self, "Erreur", msg)

    def set_determinate_mode(self, determinate: bool):
        # déterminé: 0..100 ; indéterminé: 0..0
        if determinate:
            if self.bar.maximum() == 0:
                self.bar.setRange(0, 100)
        else:
            self.bar.setRange(0, 0)

    @Slot()
    def show_status_popup(self):
        phase_txt = {
            "idle": "En attente",
            "conversion": "Conversion JSON→NDJSON",
            "filtrage": "Filtrage Polars",
            "visualisation": "Visualisation des résultats"
        }.get(self.current_phase, self.current_phase)

        elapsed = time.perf_counter() - self.elapsed_start if self.elapsed_start else 0
        QMessageBox.information(
            self, "État du traitement",
            f"Phase actuelle : {phase_txt}\nTemps écoulé : {elapsed:.2f}s"
        )

if __name__ == "__main__":
    app = QApplication([])
    w = DemoWindow()
    w.show()
    app.exec()
