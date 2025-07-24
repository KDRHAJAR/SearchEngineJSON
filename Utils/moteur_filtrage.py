
from pathlib import Path
from collections import deque
from typing import Any
from polars.datatypes import Struct, List
from PySide6.QtWidgets import QMessageBox

import json

def convertir_json_vers_ndjson_streaming(source: str, destination: str):
    """
    Convertit un fichier JSON en NDJSON, en écrivant un objet JSON par ligne.

    :param source: Chemin du fichier source JSON
    :param destination: Chemin du fichier de sortie NDJSON
    """
    try:
        with open(source, "r", encoding="utf-8") as json_file:
            try:
                data = json.load(json_file)
            except json.JSONDecodeError as e:
                print(f"Erreur de décodage JSON dans {source} : {e}")
                return False

        # Encapsule si c’est un seul objet
        if isinstance(data, dict):
            data = [data]
        elif not isinstance(data, list):
            print(f"Format inattendu dans {source} : type {type(data)}")
            return False

        with open(destination, "w", encoding="utf-8") as ndjson_file:
            for ligne in data:
                if isinstance(ligne, dict):
                    ndjson_file.write(json.dumps(ligne, ensure_ascii=False) + '\n')
                else:
                    print(f"Ignoré car pas un objet JSON : {ligne}")

        print(f"Conversion réussie : {source} → {destination}")
        return True

    except Exception as e:
        print(f"Erreur lors de la conversion de {source} : {e}")




def bfs_find_all_occurrences(schema: dict, target: str) -> list[list[tuple[str, Any]]]:
    queue = deque()
    queue.append(([], schema))
    results = []

    while queue:
        path_so_far, current = queue.popleft()
        if isinstance(current, dict):
            for key, dtype in current.items():
                if key == target:
                    results.append(path_so_far + [(key, dtype)])
                    continue
                if isinstance(dtype, Struct):
                    fields = {f.name: f.dtype for f in dtype.fields}
                    if target in fields:
                        results.append(path_so_far + [(key, dtype), (target, fields[target])])
                    queue.append((path_so_far + [(key, dtype)], fields))
                elif isinstance(dtype, List) and isinstance(dtype.inner, Struct):
                    fields = {f.name: f.dtype for f in dtype.inner.fields}
                    if target in fields:
                        results.append(path_so_far + [(key, dtype), (target, fields[target])])
                    queue.append((path_so_far + [(key, dtype)], fields))
    return results


def quote_if_needed(valeur):
    if isinstance(valeur, str) and not (valeur.startswith('"') and valeur.endswith('"')):
        return f'"{valeur}"'
    return valeur


def build_eval_expression(path, operation, valeur):
    expr = "pl.element()"
    valeur = quote_if_needed(valeur)

    for i in range(1, len(path)):
        name, typ = path[i]
        if isinstance(typ, Struct):
            expr = f'{expr}.struct.field("{name}")'
        elif isinstance(typ, List):
            rest_expr = build_eval_expression(path[i:], operation, valeur)
            expr = f'{expr}.list.eval({rest_expr})'
            return expr
        else:
            expr = f'{expr}.struct.field("{name}")'

    if operation == "eq":
        expr = f'{expr} == {valeur}'
    elif operation == "neq":
        expr = f'{expr} != {valeur}'
    elif operation == "gt":
        expr = f'{expr} > {valeur}'
    elif operation == "gte":
        expr = f'{expr} >= {valeur}'
    elif operation == "lt":
        expr = f'{expr} < {valeur}'
    elif operation == "lte":
        expr = f'{expr} <= {valeur}'
    elif operation == "contains":
        expr = f'{expr}.str.contains({valeur})'
    elif operation == "starts_with":
        expr = f'{expr}.str.starts_with({valeur})'
    elif operation == "ends_with":
        expr = f'{expr}.str.ends_with({valeur})'
    else:
        raise ValueError(f"Opération non supportée : {operation}")

    return expr


def build_inner_as_string(path, operation, valeur):
    if not path:
        raise ValueError("Le chemin est vide")

    name, typ = path[0]

    if isinstance(typ, List):
        eval_expr = build_eval_expression(path, operation, valeur)
        return f'pl.col("{name}").list.eval({eval_expr}).list.any()'

    expr = f'pl.col("{name}")'
    i = 1

    while i < len(path):
        name, typ = path[i]
        if isinstance(typ, List):
            eval_expr = build_eval_expression(path[i:], operation, valeur)
            expr = f'{expr}.struct.field("{name}").list.eval({eval_expr}).list.any()'
            return expr
        else:
            expr = f'{expr}.struct.field("{name}")'
        i += 1

    valeur = quote_if_needed(valeur)
    if operation == "eq":
        expr = f'{expr} == {valeur}'
    elif operation == "not eq":
        expr = f'{expr} != {valeur}'
    elif operation == "gt":
        expr = f'{expr} > {valeur}'
    elif operation == "gte":
        expr = f'{expr} >= {valeur}'
    elif operation == "lt":
        expr = f'{expr} < {valeur}'
    elif operation == "lte":
        expr = f'{expr} <= {valeur}'
    elif operation == "contains":
        expr = f'{expr}.str.contains({valeur})'
    elif operation == "starts_with":
        expr = f'{expr}.str.starts_with({valeur})'
    elif operation == "ends_with":
        expr = f'{expr}.str.ends_with({valeur})'
    else:
        raise ValueError(f"Opération non supportée : {operation}")

    return expr


def ask_user_confirmation(message: str) -> bool:
    msg_box = QMessageBox()
    msg_box.setText(message)
    msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
    return msg_box.exec() == QMessageBox.Yes


def format_path(path: list[tuple[str, Any]]) -> str:
    return ".".join([key for key, _ in path])

import polars as pl
from PySide6.QtWidgets import QInputDialog

def build_combined_expression(expressions: list[tuple[str, str]]) -> str:
    """
    Combine les expressions logiques fournies sous forme [(lien, expression_str), ...]
    """
    if not expressions:
        raise ValueError("Aucune expression à combiner.")

    final_expr = expressions[0][1]
    for lien, expr in expressions[1:]:
        if lien == "AND":
            final_expr = f"({final_expr}) & ({expr})"
        elif lien == "OR":
            final_expr = f"({final_expr}) | ({expr})"
        elif lien == "EXCEPT":
            final_expr = f"({final_expr}) & ~({expr})"
        else:
            raise ValueError(f"Opérateur logique non reconnu : {lien}")

    return final_expr



def moteur_filtrage(files: list[str], filtres: list[dict]):
    ndjson_files = []
    to_convert = []
    already_converted = []

    for file in files:
        ndjson_path = Path(file).with_suffix('.ndjson')
        if ndjson_path.exists():
            already_converted.append((file, str(ndjson_path)))
        else:
            to_convert.append(file)

    if not already_converted and not to_convert:
        raise ValueError("Aucun fichier fourni.")

    if already_converted:
        if ask_user_confirmation("Des fichiers NDJSON existent déjà. Voulez-vous les réutiliser ?"):
            ndjson_files.extend([nd for _, nd in already_converted])
            for file in to_convert:
                ndjson_path = Path(file).with_suffix('.ndjson')
                convertir_json_vers_ndjson_streaming(file, ndjson_path)
                ndjson_files.append(str(ndjson_path))
        else:
            all_files = [src for src, _ in already_converted] + to_convert
            for file in all_files:
                ndjson_path = Path(file).with_suffix('.ndjson')
                convertir_json_vers_ndjson_streaming(file, ndjson_path)
                ndjson_files.append(str(ndjson_path))
    else:
        for file in to_convert:
            ndjson_path = Path(file).with_suffix('.ndjson')
            convertir_json_vers_ndjson_streaming(file, ndjson_path)
            ndjson_files.append(str(ndjson_path))

    if not ndjson_files:
        raise ValueError("Aucun fichier NDJSON valide n'a pu être chargé.")

    # Chargement du schéma utilisateur
    schema=pl.read_ndjson(ndjson_files[0]).schema


    expressions = []

    for filtre in filtres:
        cible = filtre.get("nom", "").strip()
        operation = filtre.get("operation", "").strip()
        valeur = filtre.get("valeur", "")
        lien = filtre.get("lien", "AND").strip().upper()

        chemins = bfs_find_all_occurrences(schema, cible)
        chemins_uniques = list({format_path(p): p for p in chemins}.values())

        if not chemins_uniques:
            if ask_user_confirmation(f"La colonne '{cible}' est introuvable. L'ajouter manuellement ?"):
                schema[cible] = pl.String
                chemins = bfs_find_all_occurrences(schema, cible)
                chemins_uniques = list({format_path(p): p for p in chemins}.values())
                if not chemins_uniques:
                    raise ValueError(f"Impossible d'ajouter manuellement la colonne '{cible}'")
            else:
                raise ValueError(f"Colonne inconnue : {cible}")

        if len(chemins_uniques) > 1:
            chemins_affichables = [format_path(p) for p in chemins_uniques]
            chemin_choisi, ok = QInputDialog.getItem(
                None,
                "Sélection du champ",
                f"Plusieurs chemins trouvés pour '{cible}'. Lequel souhaitez-vous utiliser ?",
                chemins_affichables,
                0,
                False
            )
            if not ok or not chemin_choisi:
                raise ValueError(f"Aucun chemin sélectionné pour '{cible}'")
            chemin_selectionne = chemins_uniques[chemins_affichables.index(chemin_choisi)]
        else:
            chemin_selectionne = chemins_uniques[0]

        # Expression polars string pour ce chemin
        expr_str = build_inner_as_string(chemin_selectionne, operation, valeur)
        expressions.append((lien, expr_str))

    try:
        # Combine les expressions polars
        expr_code = build_combined_expression(expressions)
        expr = eval(expr_code)
    except Exception as e:
        raise ValueError(f"Erreur lors de la combinaison des expressions : {e}")

    # Application avec Polars
    lz = pl.scan_ndjson(
        ndjson_files,
        batch_size=100000,
        low_memory=False,
        ignore_errors=True,
        schema=schema
    )
    print(lz.filter(expr).explain())
    return lz.filter(expr).head(100).collect(
        type_coercion=True,
        engine="streaming",
        comm_subplan_elim=True,
        comm_subexpr_elim=True
    )