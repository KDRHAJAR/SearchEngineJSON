
from PySide6.QtCore import Qt

from Test.MyFixtures.Getvue import get_vue

from PySide6.QtWidgets import QLineEdit
from Test.MyFixtures.Getvue import get_vue

def test_invalid_input_blocked_by_validator(monkeypatch, qtbot, get_vue):
    """Test que le validateur empêche de saisir un nombre dans 'Nom'."""

    filter_view = get_vue("filter")
    qtbot.addWidget(filter_view)

    # Ajouter une ligne vide pour éditer
    filter_view.model._data = [["AND", "", "Equal", "Clarins", "On"]]
    filter_view.model.layoutChanged.emit()

    # Récupérer l'index de la cellule "Nom"
    index_nom = filter_view.model.index(0, 1)

    # Demander à Qt de créer un éditeur pour cet index
    delegate = filter_view.table.itemDelegate(index_nom)

    editor = delegate.createEditor(filter_view, None, index_nom)

    qtbot.addWidget(editor)

    # Essayer de saisir une valeur invalide
    editor.setText("12345")
    state = editor.validator().validate(editor.text(), 0)[0]

    # Vérifier que la saisie n'est pas acceptable
    from PySide6.QtGui import QValidator
    assert state == QValidator.Invalid, "Le validateur aurait dû bloquer la saisie numérique."
