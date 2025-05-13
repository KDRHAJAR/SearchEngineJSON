from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QPushButton
from Config.CheminIcons import *
from Config.CheminIcons import icons_path

def cree_button(name, icone, width, height):
    button = QPushButton(name)
    if icone:
        button.setIcon(QIcon(os.path.join(icons_path, icone)))
        button.setIconSize(QSize(width, height))
    button.setFixedSize(width + 20, height + 10)  # pour laisser la place au texte
    return button


    return button