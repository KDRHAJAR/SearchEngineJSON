import polars as pl
from typing import List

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

