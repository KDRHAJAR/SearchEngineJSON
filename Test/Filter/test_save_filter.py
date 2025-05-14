import json
import os
from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QMessageBox

from Test.MyFixtures.Getvue import get_vue
import Views.FilterView
import Utils.Save_Data


def test_save_filter_when_file_does_not_exist(monkeypatch, qtbot, get_vue):
    """Test sauvegarde quand le fichier n'existe pas."""

    # Monkeypatch pour désactiver show_message et QMessageBox.information
    monkeypatch.setattr(Views.FilterView, "show_message", lambda *args, **kwargs: None)
    monkeypatch.setattr(Utils.Save_Data, "show_message", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "information", lambda *args, **kwargs: None)

    filter_view = get_vue("filter")
    qtbot.addWidget(filter_view)


    filter_view.model._data = [
        ["AND", "Brand", "Equal", "Clarins", "On"],
        ["OR", "Category", "Contains", "Beauty", "Off"]
    ]
    filter_view.model.layoutChanged.emit()

    save_path = Path("../DataSet") / "filter_saved_test1.json"

    # assurer que le fichier n'existe pas au début
    if save_path.exists():
        os.remove(save_path)

    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(save_path), ""))

    filter_view.save()

    assert save_path.exists(), "Le fichier n'a pas été créé."

    with open(save_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert len(data) == 2

    os.remove(save_path)

def test_save_filter_when_file_exists(monkeypatch, qtbot, get_vue):
    """Test sauvegarde quand le fichier existe déjà."""

    # Monkeypatch pour désactiver show_message, QMessageBox.information
    monkeypatch.setattr(Views.FilterView, "show_message", lambda *args, **kwargs: None)
    monkeypatch.setattr(Utils.Save_Data, "show_message", lambda *args, **kwargs: None)
    monkeypatch.setattr(QMessageBox, "information", lambda *args, **kwargs: None)

    # Monkeypatch QMessageBox question pour simuler que l'utilisateur clique "Yes"
    monkeypatch.setattr(QMessageBox, "question", lambda *args, **kwargs: QMessageBox.StandardButton.Yes)

    filter_view = get_vue("filter")
    qtbot.addWidget(filter_view)

    # Données de test
    filter_view.model._data = [
        ["AND", "Brand", "Equal", "Clarins", "On"],
        ["OR", "Category", "Contains", "Beauty", "Off"]
    ]
    filter_view.model.layoutChanged.emit()

    save_path = Path("../DataSet") / "filter_saved_test2.json"

    # Créer le fichier avant la sauvegarde pour simuler qu'il existe déjà
    save_path.parent.mkdir(parents=True, exist_ok=True)
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump([], f)

    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(save_path), ""))

    filter_view.save()

    assert save_path.exists(), "Le fichier n'a pas été sauvegardé après confirmation."

    with open(save_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert len(data) == 2

    os.remove(save_path)

