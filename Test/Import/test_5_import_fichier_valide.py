import os



from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox

from Views.MainWindow import MainWindow
from Test.MyFixtures.Getvue import get_vue
from Test.MyFixtures.create_temp_file import *



def test_import_fichier_valide_45mb(qtbot, monkeypatch, get_vue):
    config = get_vue("configuration")
    main_window = MainWindow()
    qtbot.addWidget(main_window)
    main_window.show()

    config.size_max_file.setText("50")
    config.number_max_files.setText("5")
    config.emettre_config()

    main_window.import_view._valeurs_config = (5, 50)

    temp_file = create_temp_file(1)
    print("Taille réelle du fichier :", os.path.getsize(temp_file) / (1024 * 1024), "Mo")

    qtbot.mouseClick(main_window.menu.ImportButton, Qt.LeftButton)
    import_view = main_window.import_view

    import_view.selected_files = [temp_file]
    import_view.ImportFiles()





    model = import_view.model

    assert model.rowCount() == 1
    assert model._data[0][1] == os.path.basename(temp_file)

    os.remove(temp_file)
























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










