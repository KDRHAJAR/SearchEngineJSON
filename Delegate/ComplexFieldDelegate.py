from PySide6.QtWidgets import QStyledItemDelegate
from PySide6.QtGui import QTextDocument, QAbstractTextDocumentLayout, QPainter
from PySide6.QtCore import QSize, QRect
import json


class ComplexFieldDelegate(QStyledItemDelegate):
    def displayText(self, value, locale):
        """
        Formate les objets complexes (dict, list, json string) pour affichage HTML dans la cellule.
        """
        try:
            # Si valeur en JSON string, tenter de parser
            if isinstance(value, str) and value.strip().startswith(("{", "[")):
                try:
                    value = json.loads(value)
                except json.JSONDecodeError:
                    return value

            # Cas dictionnaire
            if isinstance(value, dict):
                return self.format_dict(value)


            if isinstance(value, list):
                first = value[0] if value else {}
                if isinstance(first, dict):
                    return self.format_dict(first)
                return str(first)

            return str(value)
        except Exception as e:
            return f"<i>Erreur</i>: {e}"

    def format_dict(self, d):
        """Affiche un dictionnaire en tableau HTML (supporte valeurs imbriquées)"""
        rows = []
        for k, v in d.items():
            # Sous-table si v est un dict
            if isinstance(v, dict):
                v_formatted = self.format_dict(v)
            elif v is None:
                v_formatted = "<i>None</i>"
            else:
                v_formatted = str(v)

            # Clé stylée : bleu + gras
            key_html = f"<span style='color:#3498db; font-weight:bold;'>{k}</span>"
            rows.append(f"<tr><td>{key_html}</td><td>{v_formatted}</td></tr>")

        return f"<table cellspacing='4'>{''.join(rows)}</table>"

    def paint(self, painter, option, index):
        """Rendu HTML dans cellule"""
        painter.save()
        doc = QTextDocument()
        doc.setHtml(self.displayText(index.data(), None))
        doc.setTextWidth(option.rect.width())
        ctx = QAbstractTextDocumentLayout.PaintContext()
        painter.translate(option.rect.topLeft())
        doc.documentLayout().draw(painter, ctx)
        painter.restore()

    def sizeHint(self, option, index):
        doc = QTextDocument()
        doc.setHtml(self.displayText(index.data(), None))

        # ✅ Ici on donne la largeur exacte de la colonne
        width = option.rect.width()
        if width <= 0:  # Qt bug parfois ici
            width = 300  # valeur par défaut raisonnable

        doc.setTextWidth(width)
        return QSize(int(doc.idealWidth()), int(doc.size().height()))


