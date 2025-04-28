from PySide6.QtWidgets import QLabel

from Utils.Load_Qss import load_qss


def create_subtitle(text):
    title_style = load_qss("Title.qss")
    subtitle = QLabel(text)
    subtitle.setObjectName("subtitlestyle")
    subtitle.setStyleSheet(title_style)
    return subtitle