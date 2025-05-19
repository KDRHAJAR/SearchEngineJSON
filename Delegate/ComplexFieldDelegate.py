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

            # Cas liste (ex. liste de dicts)
            elif isinstance(value, list):
                return "<hr>".join([
                    self.format_dict(item) if isinstance(item, dict)
                    else f"<div>{str(item)}</div>"
                    for item in value
                ])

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
        """Calcule la taille requise en fonction du contenu HTML"""
        doc = QTextDocument()
        doc.setHtml(self.displayText(index.data(), None))
        doc.setTextWidth(option.rect.width())
        return QSize(int(doc.size().width()), int(doc.size().height()))
