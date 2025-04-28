from PySide6.QtWidgets import QMessageBox


def show_message(title, text, icon=QMessageBox.Icon.Information, parent=None):
    msg = QMessageBox(parent)
    msg.setIcon(icon)
    msg.setWindowTitle(title)
    msg.setText(text)
    msg.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg.exec()
