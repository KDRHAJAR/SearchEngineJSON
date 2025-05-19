from PySide6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton
import json


class ComplexViewerDialog(QDialog):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Détail du champ")

        layout = QVBoxLayout()

        self.text = QTextEdit()
        self.text.setReadOnly(True)

        # Format proprement le contenu
        try:
            if isinstance(data, str):
                data = json.loads(data)
            self.text.setPlainText(json.dumps(data, indent=4, ensure_ascii=False))
        except Exception as e:
            self.text.setPlainText(str(data))

        layout.addWidget(self.text)

        close_btn = QPushButton("Fermer")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

        self.setLayout(layout)
        self.resize(600, 400)
