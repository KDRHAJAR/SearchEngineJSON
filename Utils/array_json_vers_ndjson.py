import json
import os


def array_json_vers_ndjson(file):
    if not os.path.isfile(file.replace(".json", ".ndjson")):
        with open(file, "r", encoding="utf-8") as f:
            donnees_json = json.load(f)

        if not isinstance(donnees_json, list):
            raise ValueError("Le fichier JSON d'entrée doit contenir un tableau JSON (liste).")

        lignes = [json.dumps(obj, ensure_ascii=False) for obj in donnees_json]
        contenu_ndjson = "\n".join(lignes)

        with open(file.replace(".json", ".ndjson"), "w", encoding="utf-8") as out:
            out.write(contenu_ndjson + "\n")