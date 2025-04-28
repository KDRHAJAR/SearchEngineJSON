import os
import json
from PySide6.QtWidgets import QMessageBox, QFileDialog

from Utils.Show_Message import show_message


def Save_data(parent, donnees):
    if not donnees:
        show_message("Avertissement", "Aucune donnée à sauvegarder.", QMessageBox.Icon.Warning)
        return



    # Sélection de l'emplacement et nom du fichier
    chemin_fichier, _ = QFileDialog.getSaveFileName(
        parent,
        "Enregistrer sous...",
        "",
        "Fichiers JSON (*.json)"
    )

    if not chemin_fichier:
        return  # L'utilisateur a annulé

    # Si le fichier existe déjà, demander confirmation pour écraser
    if os.path.exists(chemin_fichier):
        reponse = QMessageBox.question(
            parent,
            "Fichier existant",
            f"Le fichier '{os.path.basename(chemin_fichier)}' existe déjà. Voulez-vous l'écraser ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reponse != QMessageBox.StandardButton.Yes:
            return

    try:
        with open(chemin_fichier, 'w', encoding='utf-8') as f:
            json.dump(donnees, f, indent=4, ensure_ascii=False)

        show_message("Succès",
                     f"Les données ont été enregistrées dans '{os.path.basename(chemin_fichier)}'.",
                     QMessageBox.Icon.Information)
    except Exception as e:
        show_message("Erreur",
                     f"Erreur lors de la sauvegarde : {e}",
                     QMessageBox.Icon.Critical)