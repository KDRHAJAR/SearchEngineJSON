from pathlib import Path
from collections import deque
from time import sleep
from typing import Any
import json
import polars as pl
from polars.datatypes import Struct, List


def convertir_json_vers_ndjson_streaming(source: str, destination: str):
    try:
        with open(source, "r", encoding="utf-8") as json_file:
            try:
                data = json.load(json_file)
            except json.JSONDecodeError as e:
                print(f"Erreur de décodage JSON dans {source} : {e}")
                return False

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


def format_path(path: list[tuple[str, Any]]) -> str:
    return ".".join([key for key, _ in path])


def build_combined_expression(expressions: list[tuple[str, str]]) -> str:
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


def moteur_filtrage(files: list[str], filtres: list[dict], schema_override=None, expr=None):
    ndjson_files = []
    for file in files:
        ndjson_path = Path(file).with_suffix('.ndjson')
        if not ndjson_path.exists():
            convertir_json_vers_ndjson_streaming(file, ndjson_path)
        ndjson_files.append(str(ndjson_path))

    if not ndjson_files:
        raise ValueError("Aucun fichier NDJSON valide.")

    schema = schema_override or pl.read_ndjson(ndjson_files[0]).schema

    if expr is None:
        expressions = []

        for filtre in filtres:
            cible = filtre.get("nom", "").strip()
            operation = filtre.get("operation", "").strip()
            valeur = filtre.get("valeur", "")
            lien = filtre.get("lien", "AND").strip().upper()

            chemins = bfs_find_all_occurrences(schema, cible)
            chemins_uniques = list({format_path(p): p for p in chemins}.values())

            if not chemins_uniques:

                raise ValueError(f"Colonne inconnue : {cible} (non trouvée dans le schéma)")

            chemin_selectionne = chemins_uniques[0]  # pour usage direct ou prévalidé dans MainWindow
            expr_str = build_inner_as_string(chemin_selectionne, operation, valeur)
            expressions.append((lien, expr_str))

        try:
            expr_code = build_combined_expression(expressions)
            expr = eval(expr_code)
        except Exception as e:
            raise ValueError(f"Erreur lors de la combinaison des expressions : {e}")

    lz = pl.scan_ndjson(
        ndjson_files,
        batch_size=100000,
        low_memory=False,
        ignore_errors=True,
        schema=schema
    )
    sleep(3)
    print(lz.filter(expr).explain())
    return lz.filter(expr).head(100).collect(
        type_coercion=True,
        engine="streaming",
        comm_subplan_elim=True,
        comm_subexpr_elim=True
    )
