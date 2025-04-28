
from PySide6.QtCore import Qt
from PySide6.QtGui import QValidator

from Test.MyFixtures.Getvue import get_vue

from PySide6.QtWidgets import QLineEdit
from Test.MyFixtures.Getvue import get_vue

def test_invalid_input_blocked_by_validator(monkeypatch, qtbot, get_vue):
    """Test que le validateur empêche de saisir un nombre dans 'Nom'."""

    filter_view = get_vue("filter")
    qtbot.addWidget(filter_view)


    filter_view.model._data = [["AND", "", "Equal", "Clarins", "On"]]
    filter_view.model.layoutChanged.emit()


    index_nom = filter_view.model.index(0, 1)


    delegate = filter_view.table.itemDelegate(index_nom)

    editor = delegate.createEditor(filter_view, None, index_nom)

    qtbot.addWidget(editor)


    editor.setText("12345")
    state = editor.validator().validate(editor.text(), 0)[0]



    assert state == QValidator.Invalid, "Le validateur aurait dû bloquer la saisie numérique."
