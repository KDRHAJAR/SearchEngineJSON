import json
import os
from pathlib import Path

from PySide6.QtWidgets import QFileDialog
from Test.MyFixtures.Getvue import get_vue
import Utils.Show_Message
import Views.ConfigurationView


def test_save_valid_data(monkeypatch, get_vue, qtbot, tmp_path):
    """
    Cas 1 : Entrer des valeurs valides et vérifier que le fichier est créé avec le bon contenu.
    """
    config_view = get_vue("configuration")
    qtbot.addWidget(config_view)


    config_view.size_max_file.setText("123")
    config_view.number_max_files.setText("456")


    save_path = Path(__file__).parent / "DataSet"   / "config_saved.json"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **kw: (str(save_path), ""))


    config_view.save_config()


    assert save_path.exists(), "Le fichier de configuration n'a pas été créé."


    with open(save_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["size_max_file"] == "123"
    assert data["number_max_files"] == "456"
    os.remove(save_path)

def test_save_empty_fields(monkeypatch, get_vue, qtbot):
    """
    Cas 2 : Laisser les champs vides et vérifier qu'un message d'erreur s'affiche.
    """
    config_view = get_vue("configuration")
    qtbot.addWidget(config_view)


    config_view.size_max_file.setText("")
    config_view.number_max_files.setText("")


    messages = []
    def mock_show_message(title, text, icon=None, parent=None):
        messages.append((title, text))

    monkeypatch.setattr(Views.ConfigurationView, "show_message", mock_show_message)



    config_view.save_config()


    assert any("champs sont vides" in text.lower() for _, text in messages), "Aucun message d'erreur détecté."


def test_save_and_reload(monkeypatch, get_vue, qtbot, tmp_path):
    """
    Cas 3 : Sauvegarder puis relire pour vérifier la cohérence des valeurs dans l'UI.
    """
    config_view = get_vue("configuration")
    qtbot.addWidget(config_view)


    config_view.size_max_file.setText("789")
    config_view.number_max_files.setText("321")


    save_path = Path(__file__).parent / "DataSet"  / "config_saved.json"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *a, **kw: (str(save_path), ""))
    config_view.save_config()


    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **kw: (str(save_path), ""))
    config_view.upload_file()


    assert config_view.size_max_file.text() == "789"
    assert config_view.number_max_files.text() == "321"
    os.remove(save_path)

