import json
from pathlib import Path

from PySide6.QtWidgets import QFileDialog
from Test.MyFixtures.Getvue import get_vue
import Views.ConfigurationView  # Patch show_message ici

def test_upload_config_success(monkeypatch, get_vue, qtbot, tmp_path):

    data = {
        "size_max_file": 1000,     # valeur max autorisée (cohérente avec SIZE_MAX_FILE_LIMIT)
        "number_max_files": 456    # valeur arbitraire valide
    }
    test_file = Path(__file__).parent / "DataSet"  / "config_valid.json"
    test_file.write_text(json.dumps(data), encoding="utf-8")


    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **kw: (str(test_file), ""))


    messages = []

    def mock_show_message(title, text, icon=None, parent=None):
        print(">> Message affiché :", title, text)
        messages.append((title, text))

    monkeypatch.setattr(Views.ConfigurationView, "show_message", mock_show_message)

    # attacher la vue au qtbot
    config_view = get_vue("configuration")
    qtbot.addWidget(config_view)

    # appeler upload_file( ou je simule un clic sur le bouton "Upload")
    config_view.upload_file()

    # tester
    assert config_view.size_max_file.text() == "1000"
    assert config_view.number_max_files.text() == "456"
    assert any("Configuration chargée depuis" in msg[1] for msg in messages)
