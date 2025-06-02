import os
import json
import polars as pl
from collections import defaultdict


def detect_columns_from_files(files):
    colonnes = set()
    for path in files[:10]:
        try:
            temp_created = False
            if path.endswith(".json") and not os.path.isfile(path.replace(".json", ".ndjson")):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    with open(path.replace(".json", ".ndjson"), "w", encoding="utf-8") as out:
                        for row in data:
                            out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    temp_created = True

            ndjson_path = path.replace(".json", ".ndjson") if path.endswith(".json") else path
            lf = pl.scan_ndjson(ndjson_path).head(10)
            colonnes.update(lf.collect().columns)

            if temp_created:
                os.remove(ndjson_path)
        except Exception as e:
            print(f"Erreur sur {path} : {e}")
    return sorted(colonnes)


def detect_schemas_from_files(files):
    schema_map = defaultdict(list)
    for path in files[:10]:
        try:
            temp_created = False
            if path.endswith(".json") and not os.path.isfile(path.replace(".json", ".ndjson")):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    with open(path.replace(".json", ".ndjson"), "w", encoding="utf-8") as out:
                        for row in data:
                            out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    temp_created = True

            ndjson_path = path.replace(".json", ".ndjson") if path.endswith(".json") else path
            df = pl.scan_ndjson(ndjson_path).head(10).collect()

            schema = tuple((col, str(dtype)) for col, dtype in zip(df.columns, df.dtypes))
            schema_map[schema].append(os.path.basename(path))

            if temp_created:
                os.remove(ndjson_path)

        except Exception as e:
            schema_map[(("Erreur", str(e)),)].append(os.path.basename(path))

    # Formatage pour affichage
    result_schemas = []
    for idx, (schema, fichiers) in enumerate(schema_map.items(), 1):
        readable_schema = {col: dtype for col, dtype in schema}
        result_schemas.append({
            "id": f"Schéma {idx}",
            "schéma": readable_schema,
            "fichiers": fichiers
        })
    print(result_schemas)
    return result_schemas
