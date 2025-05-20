from PySide6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton
from PySide6.QtCore import Qt
import json


class ComplexViewerDialog(QDialog):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Détail du champ")

        layout = QVBoxLayout(self)

        self.text = QTextEdit()
        self.text.setReadOnly(True)

        try:
            # Parse si c'est une string JSON
            if isinstance(data, str) and data.strip().startswith(("{", "[")):
                data = json.loads(data)
        except Exception:
            pass  # on garde le contenu brut

        # Générer l'affichage HTML
        html = self.format_as_html(data)
        self.text.setHtml(html)

        layout.addWidget(self.text)

        close_btn = QPushButton("Fermer")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

        self.resize(700, 500)

    def format_dict(self, d: dict) -> str:
        rows = ""
        for k, v in d.items():
            if isinstance(v, dict):
                v_html = self.format_dict(v)
            elif v is None:
                v_html = "<i>None</i>"
            else:
                v_html = str(v)
            rows += f"<tr><td style='color:#3498db; font-weight:bold;'>{k}</td><td>{v_html}</td></tr>"
        return f"<table cellspacing='6'>{rows}</table>"

    def format_as_html(self, data) -> str:
        if isinstance(data, list):
            return "<hr>".join([self.format_dict(item) for item in data])
        elif isinstance(data, dict):
            return self.format_dict(data)
        else:
            return f"<pre>{str(data)}</pre>"
