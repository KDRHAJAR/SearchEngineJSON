import json
from pathlib import Path

from PySide6.QtWidgets import QFileDialog
from Test.MyFixtures.Getvue import get_vue
import Views.ConfigurationView


def test_upload_invalid_config(monkeypatch, get_vue, qtbot):

    data = {"size_max_file": 10000, "number_max_files": 456}

    invalid_file = Path(__file__).parent / "DataSet" / "bad_config.json"
    invalid_file.write_text(json.dumps(data), encoding="utf-8")


    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **kw: (str(invalid_file), ""))

    messages = []
    def mock_show_message(title, text, icon=None, parent=None):
        print(">> Message affiché :", title, text)
        messages.append((title, text))


    monkeypatch.setattr(Views.ConfigurationView, "show_message", mock_show_message)


    config_view = get_vue("configuration")
    qtbot.addWidget(config_view)


    config_view.upload_file()

    assert any("Erreur lors de la lecture du fichier" in msg[1] for msg in messages)
