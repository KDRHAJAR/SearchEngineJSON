import os
import json
import polars as pl
import operator
from functools import reduce

size_bar = 50
pas_bar = 50

def array_json_vers_ndjson(file):
    """
    Convertit un fichier JSON (liste d’objets) en NDJSON si ce n’est pas déjà fait.
    """
    output_file = file.replace(".json", ".ndjson")

    if os.path.isfile(output_file):
        return

    with open(file, "r", encoding="utf-8") as f:
        donnees_json = json.load(f)

    if not isinstance(donnees_json, list):
        raise ValueError("Le fichier JSON d'entrée doit contenir une liste.")

    with open(output_file, "w", encoding="utf-8") as sortie:
        for objet in donnees_json:
            ligne = json.dumps(objet, ensure_ascii=False)
            sortie.write(ligne + "\n")

def convert_list_json_to_ndjson(file_list):
    """
    Prend une liste de fichiers JSON et les convertit en NDJSON.
    Affiche une barre de progression dans le terminal.
    """
    file_list_ndjson = []
    count = len(file_list)

    for i, file in enumerate(file_list):
        array_json_vers_ndjson(file)
        file_list_ndjson.append(file.replace(".json", ".ndjson"))

        if i % pas_bar == 0 or i == count - 1:
            x = int(size_bar * (i + 1) / count)
            print("\t >  %s[%s%s] %i/%i\r" %
                  ('Converting to ndjson: ', "#" * x, "." * (size_bar - x), (i + 1), count))

    return file_list_ndjson

def read_files_polars(file_list_ndjson, fichier_filtres):
    """
    Lit des fichiers NDJSON et applique des filtres dynamiques à l'aide de Polars.
    """
    # Charger les filtres
    with open(fichier_filtres, "r", encoding="utf-8") as f:
        filtres = json.load(f)

    expressions = []

    for f in filtres:
        if f.get("on_off", "off").lower() != "on":
            continue

        colonne = f["nom"]
        operation = f["operation"]
        valeur = f["valeur"]

        match operation:
            case "eq":
                expr = pl.col(colonne) == valeur
            case "not eq":
                expr = pl.col(colonne) != valeur
            case "gt":
                expr = pl.col(colonne) > valeur
            case "gte":
                expr = pl.col(colonne) >= valeur
            case "lt":
                expr = pl.col(colonne) < valeur
            case "lte":
                expr = pl.col(colonne) <= valeur
            case "starts with":
                expr = pl.col(colonne).cast(pl.String).str.starts_with(valeur)
            case "does not start with":
                expr = ~pl.col(colonne).cast(pl.String).str.starts_with(valeur)
            case "contains":
                expr = pl.col(colonne).cast(pl.String).str.contains(valeur)
            case "does not contain":
                expr = ~pl.col(colonne).cast(pl.String).str.contains(valeur)
            case "regex":
                expr = pl.col(colonne).cast(pl.String).str.contains(valeur)
            case _:
                continue

        expressions.append(expr)


    lf = pl.scan_ndjson(file_list_ndjson)

    if expressions:
        lf = lf.filter(reduce(operator.and_, expressions))


    df = lf.collect()
    print(df)

# Exemple d'utilisation
if __name__ == "__main__":
    fichiers_json = [
        r"C:\Users\h.kdidar\Onepoint\Projet_Réel\Storage\Data\L_agora-message2file-prd.md_contact-20240801T000116Z.json",
        r"C:\Users\h.kdidar\Onepoint\Projet_Réel\Storage\Data\L_agora-message2file-prd.md_contact-20240801T000116Z.json"

    ]
    fichier_filtres = r"C:\Users\h.kdidar\Onepoint\Projet_Réel\Storage\Filtre\nathali4.json"

    fichiers_ndjson = convert_list_json_to_ndjson(fichiers_json)
    read_files_polars(fichiers_ndjson, fichier_filtres)
