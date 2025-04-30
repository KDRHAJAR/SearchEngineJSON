from PySide6.QtWidgets import QProgressBar
from PySide6.QtGui import QPainter, Qt, QBrush, QColor, QPen

from Utils.Load_Qss import load_qss


class CustomProgressBar(QProgressBar):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setStyleSheet(load_qss("ProgressBar.qss"))
        self.setTextVisible(False)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        #self.setFixedHeight(60)


    def paintEvent(self, event):
        painter = QPainter(self)#le pinceau de dessin
        painter.setRenderHint(QPainter.RenderHint.Antialiasing) # resolution de problem de pixels qui s'affiche dans les bordures de la bar

        # Dessiner le fond (gris clair)
        background_rect = self.rect() #recuper la surface du widget
        painter.setBrush(QBrush(QColor("#E0E0E0")))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(background_rect, 10, 10)  # 15 = arrondi

        # Dessiner la partie bleue
        progress = self.value() / self.maximum()
        width = int(progress * self.width())

        if width > 0:
            chunk_rect = background_rect.adjusted(0, 0, -(self.width() - width), 0)
            painter.setBrush(QBrush(QColor("#3498db")))
            painter.drawRoundedRect(chunk_rect, 10, 10)

        # Dessiner le texte (%)
        painter.setPen(QPen(Qt.GlobalColor.black))
        text = f"{self.value()}%"
        painter.drawText(background_rect, Qt.AlignmentFlag.AlignCenter, text)
