import polars as pl

def completion_rate_per_column(file_path: str, max_rows: int = 1000) -> list[tuple[str, float]]:
    """
    Calcule le taux de complétion (non-null) par colonne.
    """
    try:
        df = pl.read_ndjson(file_path).head(max_rows)
    except Exception as e:
        print(f"Erreur lecture NDJSON : {e}")
        return []

    total_rows = df.height
    if total_rows == 0:
        return []

    results = []
    for col in df.columns:
        non_nulls = df[col].is_not_null().sum()
        taux = round((non_nulls / total_rows) * 100, 2)
        results.append((col, taux))

    return sorted(results, key=lambda x: x[1])
