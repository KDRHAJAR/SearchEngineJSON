import polars as pl
from typing import List

from Utils.array_json_vers_ndjson import array_json_vers_ndjson
from Utils.build_filter_expression import build_filter_expression
from Utils.load_lazy_ndjson import load_lazy_ndjson


def harmonize_lazyframes(lfs: List[pl.LazyFrame]) -> List[pl.LazyFrame]:
    """
    Harmonise les colonnes entre plusieurs LazyFrames.
    - Ajoute les colonnes manquantes avec des valeurs nulles (castées en Utf8).
    - Réorganise les colonnes dans un ordre commun (ordre alphabétique).
    """
    if not lfs:
        return []

    # Collecte de toutes les colonnes
    colonnes_reference = set()
    schemas = []

    for lf in lfs:
        schema = lf.collect_schema()
        schemas.append(schema)
        colonnes_reference.update(schema.keys())

    colonnes_reference = sorted(colonnes_reference)

    harmonized = []
    for lf, schema in zip(lfs, schemas):
        missing = set(colonnes_reference) - set(schema)
        lf = lf.with_columns([pl.lit(None).cast(pl.Utf8).alias(c) for c in missing])
        lf = lf.select(colonnes_reference)
        harmonized.append(lf)

    return harmonized


def rechercher_dans_plusieurs_fichiers(fichiers: List[str], filters: List[dict]) -> pl.LazyFrame:
    """
    Applique des filtres à une liste de fichiers JSON/NDJSON
    et retourne un LazyFrame concaténé avec colonnes harmonisées.
    """
    all_lazyframes = []

    for json_file in fichiers:
        # Convertit .json en .ndjson si nécessaire
        array_json_vers_ndjson(json_file)

        ndjson_file = json_file.replace(".json", ".ndjson")
        lf = load_lazy_ndjson(ndjson_file)

        # Appliquer les filtres
        available_columns = list(lf.collect_schema().keys())
        filter_expr = build_filter_expression(filters, available_columns)
        filtered = lf.filter(filter_expr)

        all_lazyframes.append(filtered)

    # Harmoniser les colonnes entre fichiers
    harmonized_frames = harmonize_lazyframes(all_lazyframes)

    return pl.concat(harmonized_frames)
