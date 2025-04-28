
import os
from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QMessageBox

from Test.MyFixtures.Getvue import get_vue
import Views.FilterView
import Utils.Save_Data


def test_save_invalid_data(monkeypatch, qtbot, get_vue):
    """Test que la sauvegarde échoue avec des données invalides."""

    # Préparer un espion pour détecter si show_message est appelé
    show_message_called = {"called": False}

    def fake_show_message(*args, **kwargs):
        show_message_called["called"] = True

    # Monkeypatch show_message pour capter son appel
    monkeypatch.setattr(Views.FilterView, "show_message", fake_show_message)
    monkeypatch.setattr(Utils.Save_Data, "show_message", fake_show_message)

    # Ne pas avoir de boîtes de dialogue inutiles
    monkeypatch.setattr(QMessageBox, "question", lambda *args, **kwargs: QMessageBox.Yes)
    monkeypatch.setattr(QMessageBox, "information", lambda *args, **kwargs: None)

    filter_view = get_vue("filter")
    qtbot.addWidget(filter_view)

    # Données invalides : "on_off" = "Maybe" au lieu de "On" ou "Off"
    filter_view.model._data = [
        ["AND", "Brand", "Equal", "Clarins", "Maybe"],  # <- on_off invalide
        ["OR", "Category", "Contains", "Beauty", "Off"]
    ]
    filter_view.model.layoutChanged.emit()

    save_path = Path("../DataSet") / "filter_saved_invalid.json"

    # S'assurer que le fichier n'existe pas
    if save_path.exists():
        os.remove(save_path)

    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(save_path), ""))

    filter_view.save()

    # Vérifier qu'un message d'erreur a été affiché
    assert show_message_called["called"], "Le message d'erreur n'a pas été affiché pour données invalides."

    # Vérifier que le fichier n'a pas été créé
    assert not save_path.exists(), "Le fichier ne devrait pas être créé avec des données invalides."
