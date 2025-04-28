
from PySide6.QtWidgets import QMessageBox

from Test.MyFixtures.create_temp_file import create_temp_file
from Views.MainWindow import MainWindow
from PySide6.QtCore import Qt







def test_import_taille_depassee(qtbot, monkeypatch):
    """test d'integration entre configuration etr import"""
    main_window = MainWindow()
    qtbot.addWidget(main_window)
    main_window.show()


    qtbot.mouseClick(main_window.menu.ImportButton, Qt.LeftButton)
    import_view = main_window.import_view


    import_view._valeurs_config = (5, 50)


    fichier_trop_gros = create_temp_file(55)

    # Forcer le fichier comme sélectionné
    import_view.selected_files = [fichier_trop_gros]

    #Simuler le message d'erreur
    warning_called = {"shown": False, "title": "", "text": ""}

    def fake_warning(parent, title, text):
        warning_called["shown"] = True
        warning_called["title"] = title
        warning_called["text"] = text

    monkeypatch.setattr(QMessageBox, "warning", fake_warning)

    # importer
    import_view.ImportFiles()

    # Assertions
    assert warning_called["shown"] is True
    assert "Aucun fichier ne respecte la taille permise." in warning_called["text"]
    assert import_view.model.rowCount() == 0