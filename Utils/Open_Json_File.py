import os
import json
from PySide6.QtWidgets import QFileDialog, QMessageBox

def open_json_file(parent, text, titre="Choisir un fichier JSON", filtre="Fichiers JSON (*.json)"):
    """
    Ouvre un QFileDialog, lit un fichier JSON et retourne le contenu + chemin.
    En cas d'erreur, affiche une popup et retourne (None, None)
    """
    directory = os.path.join("Storage", text)
    fichier, _ = QFileDialog.getOpenFileName(parent, titre, directory, filtre)

    if not fichier:
        return None, None

    try:
        with open(fichier, "r", encoding="utf-8") as f:
            contenu = json.load(f)
        return contenu, fichier

    except Exception as e:
        QMessageBox.critical(parent, "Erreur", f"Impossible de charger le fichier : {e}")
        return None, None
