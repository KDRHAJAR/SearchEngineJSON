from PySide6.QtGui import Qt
from PySide6.QtWidgets import QApplication, QProgressDialog, QPushButton, QVBoxLayout, QWidget
import sys
import time

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ProgressDialog Example")

        self.button = QPushButton("Start Long Task")
        self.button.clicked.connect(self.start_long_task)

        layout = QVBoxLayout()
        layout.addWidget(self.button)
        self.setLayout(layout)

    def start_long_task(self):
        progress = QProgressDialog("Opération en cours hajar...", "Annuler", 0, 100, self)
        #titre de la popup
        progress.setWindowTitle("Chargement")
        progress.setWindowModality(Qt.ApplicationModal)
        progress.show()

        for i in range(101):
            progress.setValue(i)
            QApplication.processEvents()  # Important pour laisser Qt mettre à jour l'affichage
            time.sleep(0.03)  # Simule une tâche lente

            if progress.wasCanceled():
                break

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
