import json
import os
from pathlib import Path

from PySide6.QtWidgets import QFileDialog

from Test.MyFixtures.Getvue import get_vue

def test_import_valid_filter_file(monkeypatch, qtbot, get_vue):
    """Test : Charger un fichier de filtres JSON valide et vérifier l'affichage."""

    #  je suis sur la page "Filtre"
    filter_view = get_vue("filter")
    qtbot.addWidget(filter_view)

    #  Préparer un fichier JSON valide pour les filtres
    test_filters = [
        {"lien": "AND", "nom": "Brand", "operation": "Equal", "valeur": "Clarins", "on_off": "On"},
        {"lien": "OR", "nom": "Category", "operation": "Contains", "valeur": "Beauty", "on_off": "Off"}
    ]


    temp_path = Path("../DataSet") / "filter_upload_test.json"


    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(test_filters, f, indent=4, ensure_ascii=False)

    # 3. When : je clique sur "Upload" et je sélectionne un fichier JSON valide
    # => Monkeypatch QFileDialog.getOpenFileName pour éviter d'ouvrir une vraie boîte de dialogue
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args, **kwargs: (str(temp_path), ""))

    # Appeler la fonction de l'interface qui gère le chargement
    filter_view.load()

    # 4. Then : les filtres sont affichés dans la liste
    assert filter_view.model.rowCount() == len(test_filters), \
        f"Nombre de lignes attendu {len(test_filters)}, trouvé {filter_view.model.rowCount()}"

    # les valeurs affichées sont les mêmes que celles du fichier
    for row, expected_filter in enumerate(test_filters):
        for col, key in enumerate(["lien", "nom", "operation", "valeur", "on_off"]):
            index = filter_view.model.index(row, col)
            displayed_value = filter_view.model.data(index)
            assert displayed_value == expected_filter[key], \
                f"Erreur ligne {row + 1}, colonne '{key}': attendu '{expected_filter[key]}', trouvé '{displayed_value}'"

    # 6. Nettoyer : supprimer le fichier temporaire
    os.remove(temp_path)
