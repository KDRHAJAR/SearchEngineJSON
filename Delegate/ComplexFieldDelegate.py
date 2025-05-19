from PySide6.QtWidgets import QStyledItemDelegate
from PySide6.QtGui import QTextDocument, QAbstractTextDocumentLayout, QPainter
from PySide6.QtCore import QSize, QRect

class ComplexFieldDelegate(QStyledItemDelegate):
    def displayText(self, value, locale):
        import json
        if isinstance(value, dict):
            rows = "".join([f"<tr><td><b>{k}</b></td><td>{v}</td></tr>" for k, v in value.items()])
            return f"<table>{rows}</table>"
        elif isinstance(value, list):
            parts = []
            for item in value:
                if isinstance(item, dict):
                    rows = "".join([f"<tr><td><b>{k}</b></td><td>{v}</td></tr>" for k, v in item.items()])
                    parts.append(f"<table>{rows}</table>")
            return "<br>".join(parts)
        elif isinstance(value, str) and value.strip().startswith("{"):
            try:
                parsed = json.loads(value)
                return self.displayText(parsed, locale)
            except:
                return value
        return str(value)

    def paint(self, painter, option, index):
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
        doc.setTextWidth(option.rect.width())
        return QSize(option.rect.width(), int(doc.size().height()))
