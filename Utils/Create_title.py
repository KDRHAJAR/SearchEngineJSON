from PySide6.QtWidgets import QLabel

from Utils.Load_Qss import load_qss


def create_title(text):
    title_style=load_qss("Title.qss")
    title = QLabel(text)
    title.setObjectName("titlestyle")
    title.setStyleSheet(title_style)
    return title