import polars as pl
import json
import os

def detect_columns_from_files(files):
    colonnes = set()
    for path in files[:10]:
        try:
            if path.endswith(".json") and not os.path.isfile(path.replace(".json", ".ndjson")):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    with open(path.replace(".json", ".ndjson"), "w", encoding="utf-8") as out:
                        for row in data:
                            out.write(json.dumps(row, ensure_ascii=False) + "\n")

            ndjson = path.replace(".json", ".ndjson") if path.endswith(".json") else path
            lf = pl.scan_ndjson(ndjson).head(10)
            columns = lf.collect().columns
            colonnes.update(columns)
        except Exception as e:
            print(f"Erreur sur {path} : {e}")
    return sorted(colonnes)
