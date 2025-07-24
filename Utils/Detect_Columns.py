import polars as pl

def detect_global_schema(ndjson_list: list[str]) -> dict[str, str]:
    try:
        if not ndjson_list:
            print("Liste de fichiers NDJSON vide.")
            return {}

        # Lecture paresseuse + collecte de 10 lignes (max) pour déterminer le schéma
        df = pl.scan_ndjson(ndjson_list).head(10).collect()

        # Récupération du schéma sous forme dict : {colonne: type en string}
        schema_dict = {k: str(v) for k, v in df.schema.items()}
        print(f"detect global schema : {schema_dict}")

        return schema_dict

    except Exception as e:
        print(f"Erreur lors de la détection du schéma global : {e}")
        return {}
