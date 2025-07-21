import polars as pl
def detect_global_schema(ndjson_list):
    try:
        if not ndjson_list:
            print("Liste de fichiers NDJSON vide.")
            return {}

        # Lecture de 10 lignes (ou moins) sur tous les fichiers NDJSON (suppose schéma homogène)
        df = pl.scan_ndjson(ndjson_list).head(10).collect()

        # Récupération du schéma (dict: {nom_colonne: DataType})
        schema_dict = df.schema

        # Conversion en format lisible : {colonne: "type"}
        readable_schema = {col: str(dtype) for col, dtype in schema_dict.items()}
        print(readable_schema)
        return readable_schema

    except Exception as e:
        print(f"Erreur lors de la détection du schéma global : {e}")
        return {}
