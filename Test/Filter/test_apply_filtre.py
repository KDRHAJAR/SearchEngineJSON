from PySide6.QtCore import QModelIndex

from Test.MyFixtures.Getvue import get_vue  # fixture personnalisée

def test_on_apply_clicked_empty_model_filter(qtbot, capsys, get_vue):

    filter_view = get_vue("filter")
    qtbot.addWidget(filter_view)


    filter_view.on_apply_clicked()

    capture = capsys.readouterr()
    assert "Aucun filtre défini." in capture.out


def test_apply_clicked_after_file_import(qtbot, get_vue, tmp_path):

    test_file = tmp_path / "test.ndjson"
    test_file.write_text('{"brand": "clarins", "category": "cosmetics"}\n', encoding='utf-8')




    import_view = get_vue("import")
    filter_view = get_vue("filter")


    import_view.selected_files = [str(test_file)]
    import_view.ImportFiles()  # Appelle directement l'import logique

    # émission du signal pour que filterView reçoive les colonnes
    colonnes_detectee = ["brand", "category"]
    import_view.fichiers_importes.emit(colonnes_detectee)

    # 5. Ajouter une ligne de filtre
    filter_view.add_filter_row()
    model = filter_view.table.model()  # ou filter_view.table.model(), selon ton code réel

    values = ["AND", "brand", "eq", "clarins", "On"]
    for col, val in enumerate(values):
        index = model.index(0, col, QModelIndex())
        model.setData(index, val)


    with qtbot.waitSignal(filter_view.filters_applied, timeout=1000) as blocker:
        filter_view.on_apply_clicked()

    expected = [{
        "lien": "AND",
        "nom": "brand",
        "operation": "eq",
        "valeur": "clarins",
        "on_off": "On"
    }]
    assert blocker.args == [expected]