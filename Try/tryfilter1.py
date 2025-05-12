import polars as pl
import json
import os
from typing import List, Callable


# ----------------- Conversion JSON vers NDJSON -----------------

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


# ----------------- Chargement du NDJSON avec cast -----------------

def load_lazy_ndjson(file_path: str) -> pl.LazyFrame:
    lf = pl.scan_ndjson(file_path)
    schema = lf.collect_schema()

    def safe_serialize(x):
        try:
            if isinstance(x, list):
                return json.dumps([dict(item) if hasattr(item, "__iter__") and not isinstance(item, str) else item for item in x], ensure_ascii=False)
            elif hasattr(x, "to_dict"):
                return json.dumps(x.to_dict(as_series=False), ensure_ascii=False)
            else:
                return json.dumps(x, ensure_ascii=False)
        except Exception:
            return str(x)

    casted = []
    for col, dtype in schema.items():
        if isinstance(dtype, (pl.Struct, pl.List)):
            casted.append(
                pl.col(col).map_elements(safe_serialize, return_dtype=pl.Utf8).alias(col)
            )
        elif dtype not in (pl.Int64, pl.Float64, pl.Utf8, pl.Boolean):
            casted.append(pl.col(col).cast(pl.Utf8).alias(col))
        else:
            casted.append(pl.col(col))

    return lf.select(casted)


# ----------------- Génération de l'expression de filtre -----------------

def build_filter_expression(filters: List[dict], available_columns: List[str]) -> pl.Expr:
    ops_map = {
        "eq": lambda col, val: col == val,
        "not eq": lambda col, val: col != val,
        "gt": lambda col, val: col > val,
        "gte": lambda col, val: col >= val,
        "lt": lambda col, val: col < val,
        "lte": lambda col, val: col <= val,
        "starts with": lambda col, val: col.str.starts_with(val),
        "does not start with": lambda col, val: ~col.str.starts_with(val),
        "contains": lambda col, val: col.str.contains(val),
        "does not contain": lambda col, val: ~col.str.contains(val),
        "regex": lambda col, val: col.str.contains(val)
    }

    active_filters = [f for f in filters if f["on_off"].lower() == "on"]
    if not active_filters:
        return pl.lit(True)

    expr = None

    for f in active_filters:
        if f["nom"] not in available_columns:
            print(f"⚠️ Colonne '{f['nom']}' absente — filtre ignoré")
            continue

        col_expr = pl.col(f["nom"]).cast(pl.Utf8)
        operation = ops_map[f["operation"].lower()]
        condition = operation(col_expr, f["valeur"])

        if expr is None:
            expr = condition
        else:
            lien = f["lien"].lower()
            if lien == "and":
                expr = expr & condition
            elif lien == "or":
                expr = expr | condition
            elif lien == "except":
                expr = expr & ~condition

    return expr if expr is not None else pl.lit(True)


# ----------------- Fonction principale pour plusieurs fichiers -----------------

def rechercher_dans_plusieurs_fichiers(json_files: List[str], filter_file: str) -> pl.LazyFrame:
    with open(filter_file, "r", encoding="utf-8") as f:
        filters = json.load(f)

    all_lazyframes = []

    for json_file in json_files:
        ndjson_file = json_file.replace(".json", ".ndjson")
        array_json_vers_ndjson(json_file)

        lf = load_lazy_ndjson(ndjson_file)
        available_columns = list(load_lazy_ndjson(ndjson_file).collect_schema().keys())
        filter_expr = build_filter_expression(filters, available_columns)
        filtered = lf.filter(filter_expr)

        all_lazyframes.append(filtered)

    return pl.concat(all_lazyframes)


# ----------------- Exemple d'utilisation -----------------

if __name__ == "__main__":
    fichiers_json = [
        r"C:\Users\h.kdidar\Onepoint\the_one_to_rule_them_all_v2\Storage\Data\l_agora-message2file-prd.md_contact-20240801T020200Z.json",
        r"C:\Users\h.kdidar\Onepoint\the_one_to_rule_them_all_v2\Storage\Data\L_agora-message2file-prd.md_contact-20240801T000116Z.ndjson",
        r"C:\Users\h.kdidar\Onepoint\the_one_to_rule_them_all_v2\Storage\Data\l_agora-message2file-prd.md_contact-20240801T010209Z.json"
    ]

    fichier_filtres = r"C:\Users\h.kdidar\Onepoint\the_one_to_rule_them_all_v2\Storage\Filtre\clarins.json"

    result = rechercher_dans_plusieurs_fichiers(fichiers_json, fichier_filtres)

    # Affiche le graphe si Graphviz est installé
    try:
        result.show_graph()
    except ImportError:
        print("⚠️ Graphviz non installé — impossible d'afficher le graphe d'exécution.")

    print(result.collect())
