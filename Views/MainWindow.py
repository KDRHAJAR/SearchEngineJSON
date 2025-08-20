import time
from pathlib import Path

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
    QStackedWidget, QSizePolicy, QMessageBox, QInputDialog
)
from PySide6.QtCore import QThreadPool
import polars as pl

from Utils.Show_Message import show_message
from Utils.moteur_filtrage import (
    bfs_find_all_occurrences, build_inner_as_string,
    build_combined_expression, format_path
)

from Views.SchemaViewer import SchemaViewer
from Views.SidebarView import SideBarView
from Views.ImportView import ImportView
from Views.ConfigurationView import ConfigurationView
from Views.FilterView import FilterView
from Views.VisualisationView import VisualisationView
from Views.StatisticsView import StatisticsView
from Views.ComposantFermer import ComposantFermer

from Worker.ConversionWorker import ConversionWorker
from Worker.FiltrageWorker import FiltrageWorker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.schema_viewer = None
        self.statistic_view = None
        self.visualisation_view = None
        self.filterview = None
        self.closetab = None
        self.stacked_widget = None
        self.config_view = None
        self.import_view = None
        self.right_layout = None
        self.right_container = None
        self.menu = None
        self.old_pos = None
        self.thread_pool = QThreadPool()
        self._workers = set()         # garder les workers en vie jusqu'aux signaux
        self._schema_cache = {}       # key = 1er ndjson path, value = schema (Polars)

        geometry = self.screen().availableGeometry()
        self.setFixedSize(int(geometry.width() * 0.9), int(geometry.height() * 0.95))
        self.setWindowFlags(Qt.FramelessWindowHint)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)

        self.init_ui()


    def init_ui(self):
        sidebar_widget = self.create_sidebar_widget()
        self.main_layout.addWidget(sidebar_widget)

        central_widget = self.create_central_widget()
        self.main_layout.addWidget(central_widget)

        self.connect_signals()

    def create_sidebar_widget(self):
        sidebar_widget = QWidget()
        sidebar_widget.setStyleSheet("background-color: white;")

        screen_width = self.screen().availableGeometry().width()
        sidebar_width = int(screen_width * 0.19)
        sidebar_widget.setFixedWidth(sidebar_width)

        sidebar_layout = QVBoxLayout(sidebar_widget)
        self.menu = SideBarView()
        sidebar_layout.addWidget(self.menu)
        return sidebar_widget

    def create_central_widget(self):
        self.right_container = QWidget()
        self.right_layout = QVBoxLayout(self.right_container)
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(0)

        self.closetab = ComposantFermer(self)
        self.closetab.setFixedWidth(150)
        self.right_layout.addWidget(self.closetab, alignment=Qt.AlignmentFlag.AlignRight)
        self.right_container.setStyleSheet("background-color: white;")

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setContentsMargins(0, 0, 0, 0)
        self.stacked_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.import_view = ImportView()
        self.config_view = ConfigurationView()
        self.filterview = FilterView()
        self.visualisation_view = VisualisationView()
        self.statistic_view = StatisticsView()
        self.schema_viewer = SchemaViewer([])

        self.stacked_widget.addWidget(self.config_view)
        self.stacked_widget.addWidget(self.import_view)
        self.stacked_widget.addWidget(self.filterview)
        self.stacked_widget.addWidget(self.visualisation_view)
        self.stacked_widget.addWidget(self.statistic_view)
        self.stacked_widget.addWidget(self.schema_viewer)

        self.right_layout.addWidget(self.stacked_widget)
        return self.right_container

    def connect_signals(self):
        self.config_view.configSizeSignal.connect(self.import_view.set_max_file_size)
        self.config_view.configNumberSignal.connect(self.import_view.set_max_file_count)
        self.filterview.filters_applied.connect(self.appliquer_filtre_aux_fichiers)

        self.menu.ImportButton.clicked.connect(lambda: self.switch_view(self.import_view, grey=True))
        self.menu.ConfigurationButton.clicked.connect(lambda: self.switch_view(self.config_view))
        self.menu.FiltresButton.clicked.connect(lambda: self.switch_view(self.filterview))
        self.menu.VisualizationButton.clicked.connect(lambda: self.switch_view(self.visualisation_view))
        self.menu.StatisticsButton.clicked.connect(lambda: self.switch_view(self.statistic_view, grey=True))

        self.import_view.fichiers_importes.connect(self.filterview.mettre_a_jour_colonnes)
        self.import_view.fichiers_importes.connect(self.statistic_view.get_number_of_Columns)
        self.import_view.schemas_detectes.connect(self.statistic_view.recevoir_schemas)
        self.import_view.file_ndjson_signal.connect(self.statistic_view.update_null_column_card)
        self.import_view.files_name_signal.connect(self.statistic_view.get_number_of_files)
        self.import_view.files_name_signal.connect(self.statistic_view.size_imported)
        self.import_view.apercu_dataframe.connect(self.statistic_view.afficher_apercu)


    @Slot(list)
    def appliquer_filtre_aux_fichiers(self, filtres):

        fichiers = self.import_view.selected_files
        if not fichiers:
            show_message("Fichiers manquants", "Veuillez importer des fichiers avant d'appliquer un filtre.", parent=self)
            return
        if not filtres:
            show_message("Aucun filtre actif", "Activez au moins un filtre (On) avant Apply.", parent=self)
            return

        self.filterview.progress_reset("Préparation…")
        self.filterview.apply_button.setEnabled(False)

        base_ndjson_files, files_to_convert = self._preparer_conversion(fichiers)

        # cas: aucun NDJSON du tout
        if not base_ndjson_files and not files_to_convert:
            self._ui_reset_ready("Aucun fichier NDJSON utilisable.")
            self.filterview.apply_button.setEnabled(True)
            return

        # Rien à convertir → on passe direct au filtrage en réutilisant un schéma en cache
        if not files_to_convert:
            self.filterview.progress_set_indeterminate("Filtrage Polars…")
            try:
                schema = self._get_schema_once(base_ndjson_files)
            except Exception as e:
                self._ui_reset_ready(str(e))
                return
            self._apres_conversion_lancer_filtrage(base_ndjson_files, schema, filtres)
            return

        # Conversion en arrière-plan
        conv = ConversionWorker(files_to_convert, base_ndjson_files)
        conv.setAutoDelete(False)
        self._workers.add(conv)

        def _cleanup_conv():
            self._workers.discard(conv)
            conv.setAutoDelete(True)

        def _on_conv_finished(ndjson_files, schema):
            # cache le schéma pour réutilisation future
            if ndjson_files and schema is not None:
                self._schema_cache[ndjson_files[0]] = schema
            self._apres_conversion_lancer_filtrage(ndjson_files, schema, filtres)

        conv.signals.started.connect(self.filterview.progress_start_conversion)
        conv.signals.tick.connect(self.filterview.progress_tick_conversion)
        conv.signals.error.connect(self._on_worker_error)
        conv.signals.finished.connect(_on_conv_finished)
        conv.signals.finished.connect(_cleanup_conv)
        conv.signals.error.connect(_cleanup_conv)

        self.thread_pool.start(conv)


    def _apres_conversion_lancer_filtrage(self, ndjson_files, schema, filtres):
        if not ndjson_files:
            self._ui_reset_ready("Aucun fichier NDJSON utilisable.")
            return

        # schéma: si ConversionWorker ne l’a pas fourni, le récupérer une fois (cache)
        if schema is None:
            try:
                schema = self._get_schema_once(ndjson_files)
            except Exception as e:
                self._ui_reset_ready(str(e))
                return

        # Barre en indéterminé pendant Polars collect()
        self.filterview.progress_set_indeterminate("Filtrage Polars…")

        # Build de l'expression à partir du schéma
        expressions = []
        for filtre in filtres:
            cible = filtre.get("nom", "").strip()
            operation = filtre.get("operation", "").strip()
            valeur = filtre.get("valeur", "")
            lien = filtre.get("lien", "AND").strip().upper()

            chemins = bfs_find_all_occurrences(schema, cible)
            chemins_uniques = list({format_path(p): p for p in chemins}.values())

            if not chemins_uniques:
                self._ui_reset_ready(f"La colonne '{cible}' n'a pas été trouvée dans le schéma.")
                return

            chemin_selectionne = self.choisir_chemin_si_multiple(cible, chemins_uniques)
            if chemin_selectionne is None:
                self._ui_reset_ready("Sélection de chemin annulée.")
                return

            expr_str = build_inner_as_string(chemin_selectionne, operation, valeur)
            expressions.append((lien, expr_str))

        try:
            expr_code = build_combined_expression(expressions)
            expr = eval(expr_code)
        except Exception as e:
            self._ui_reset_ready(f"Expression invalide : {e}")
            return

        # Lancer le worker de filtrage
        filt = FiltrageWorker(ndjson_files, filtres, schema_override=schema, expr=expr)
        filt.setAutoDelete(False)
        self._workers.add(filt)

        def _cleanup_filtrage():
            self._workers.discard(filt)
            filt.setAutoDelete(True)

        filt.signals.finished.connect(self._afficher_resultats_filtrage)
        filt.signals.error.connect(self._on_worker_error)
        filt.signals.finished.connect(_cleanup_filtrage)
        filt.signals.error.connect(_cleanup_filtrage)

        self.thread_pool.start(filt)


    def _get_schema_once(self, ndjson_files: list[str]):
        """Renvoie le schéma depuis le cache sinon l'infère une seule fois puis le cache."""
        if not ndjson_files:
            raise ValueError("Aucun NDJSON fourni pour inférer le schéma.")
        key = ndjson_files[0]
        if key in self._schema_cache:
            return self._schema_cache[key]
        # Inférence **une seule fois** (lazy, rapide) puis mise en cache
        schema = pl.read_ndjson(key).schema
        self._schema_cache[key] = schema
        return schema

    def _preparer_conversion(self, fichiers) -> tuple[list[str], list[str]]:
        """Retourne (ndjson_deja_presents, fichiers_a_convertir) après confirmation utilisateur."""

        to_convert, already_converted = [], []

        for file in fichiers:
            ndjson_path = Path(file).with_suffix('.ndjson')
            if ndjson_path.exists():
                already_converted.append((file, str(ndjson_path)))
            else:
                to_convert.append(file)

        base_ndjson_files = []


        if already_converted:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Question)
            msg.setWindowTitle("Fichiers NDJSON déjà présents")
            msg.setText("Des fichiers NDJSON existent déjà. Voulez-vous les réutiliser ?")
            msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            choice = msg.exec()

            if choice == QMessageBox.StandardButton.Yes:
                base_ndjson_files = [nd for _, nd in already_converted]
                files_to_convert = to_convert
            else:
                files_to_convert = [src for src, _ in already_converted] + to_convert
        else:
            files_to_convert = to_convert

        return base_ndjson_files, files_to_convert

    def choisir_chemin_si_multiple(self, cible, chemins_uniques):
        if len(chemins_uniques) == 1:
            return chemins_uniques[0]

        chemins_affichables = [format_path(p) for p in chemins_uniques]
        chemin_choisi, ok = QInputDialog.getItem(
            self, "Sélection du champ",
            f"Plusieurs chemins trouvés pour '{cible}'. Lequel souhaitez-vous utiliser ?",
            chemins_affichables, 0, False
        )
        if not ok or not chemin_choisi:
            return None
        return chemins_uniques[chemins_affichables.index(chemin_choisi)]

    def _on_worker_error(self, msg: str):
        self.filterview.progress_finish_error(msg)
        self.filterview.apply_button.setEnabled(True)

    @Slot(object)
    def _afficher_resultats_filtrage(self, df):
        self.filterview.progress_finish_success()
        self.visualisation_view.afficher_resultat(df)
        self.stacked_widget.setCurrentWidget(self.visualisation_view)
        self.filterview.apply_button.setEnabled(True)

    # ---------- Divers UI ----------
    def _ui_reset_ready(self, message=None):
        if message:
            show_message("Information", message, parent=self)
        self.filterview.apply_button.setEnabled(True)
        self.filterview.progress_reset("Prêt…")

    def switch_view(self, widget, grey=False):
        self.stacked_widget.setCurrentWidget(widget)
        color = "#f2f2f2" if grey else "white"
        self.right_container.setStyleSheet(f"background-color: {color};")

    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPos()

    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.pos() + delta)
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None
