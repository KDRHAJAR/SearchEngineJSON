from PySide6.QtCore import Signal, Qt, QTimer
from PySide6.QtWidgets import QProgressBar
from PySide6.QtGui import QPainter, QBrush, QColor, QPen

from Utils.Load_Qss import load_qss


class CustomProgressBar(QProgressBar):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)


        self.setStyleSheet(load_qss("ProgressBar.qss"))

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setTextVisible(True)
        self.setRange(0, 100)
        self.setValue(0)

        # État indéterminé (animation)
        self._indeterminate = False
        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._on_tick)
        self._anim_offset = 0

    # ---- Interaction ----
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def set_indeterminate(self, on: bool):
        """Passe en mode indéterminé (busy) ou déterminé (0..100)."""
        self._indeterminate = bool(on)
        if on:
            # Range 0..0 = indéterminé pour l’accessibilité (même si on dessine custom)
            self.setRange(0, 0)
            self._anim_offset = 0
            self._anim_timer.start(30)  # fluide mais léger
        else:
            self._anim_timer.stop()
            self.setRange(0, 100)
            self._anim_offset = 0
        self.update()

    # ---- Animation ----
    def _on_tick(self):
        self._anim_offset = (self._anim_offset + 6) % (self.width() + int(self.width() * 0.3) + 1)
        self.update()

    # ---- Rendu custom ----
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        radius = 10

        # Fond
        painter.setBrush(QBrush(QColor("#E0E0E0")))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(rect, radius, radius)

        # Chunk déterminé ou indéterminé
        if self._indeterminate or self.maximum() == 0:  # sécurité anti division par 0
            # Indéterminé : un pavé qui défile
            chunk_w = max(20, int(self.width() * 0.32))
            x = self._anim_offset - chunk_w
            chunk_rect = rect.adjusted(x, 0, x + chunk_w - self.width(), 0)
            painter.setBrush(QBrush(QColor("#3498db")))
            painter.drawRoundedRect(chunk_rect, radius, radius)
        else:
            # Déterminé : largeur selon la valeur
            # (on protège contre des bornes non standard)
            span = max(1, self.maximum() - self.minimum())
            val = max(self.minimum(), min(self.value(), self.maximum()))
            progress = (val - self.minimum()) / span
            width = int(progress * self.width())
            if width > 0:
                chunk_rect = rect.adjusted(0, 0, -(self.width() - width), 0)
                painter.setBrush(QBrush(QColor("#3498db")))
                painter.drawRoundedRect(chunk_rect, radius, radius)

        # Texte (priorité au format défini via setFormat)
        painter.setPen(QPen(Qt.GlobalColor.black))
        text = self.text() if self.text() else f"{self.value()}%"
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
        # à la fin de paintEvent
        if self.maximum() == 0 or getattr(self, "_indeterminate", False):
            text = self.text() or "En cours…"  # JAMAIS f"{self.value()}%"
        else:
            text = self.text() or f"{self.value()}%"
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
