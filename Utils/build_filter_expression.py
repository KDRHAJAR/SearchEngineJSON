from typing import List

import polars as pl
def build_filter_expression(filters: List[dict], available_columns: List[str]) -> pl.Expr:
    ops_map = {
        "eq": lambda col, val: col.is_null() if val in [None, "None", "null", ""] else col == val,
        "not eq": lambda col, val: col.is_not_null() if val in [None, "None", "null", ""] else col != val,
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
            print(f"Colonne '{f['nom']}' absente — filtre ignoré")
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
