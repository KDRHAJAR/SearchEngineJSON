import polars as pl
import json
def decode_json_columns(df: pl.DataFrame, columns_to_decode: list[str]) -> pl.DataFrame:
    new_columns = []

    for col in columns_to_decode:
        try:

            if df[col].null_count() == df.height:
                print(f"ignoré : '{col}' — car toutes les valeurs sont nulles.")
                continue


            first_valid = df[col].drop_nulls()[0]
            if isinstance(first_valid, str) and first_valid.strip().startswith("{"):
                parsed = json.loads(first_valid)
                if isinstance(parsed, dict):
                    field_names = list(parsed.keys())



                    struct_series = (
                        df[col]
                        .str.json_decode()
                        .struct.rename_fields(field_names)
                    )

                    new_columns.append(struct_series.alias(col))

        except Exception as e:
            print(f"Erreur dans les colonnes : '{col}' : {e}")
            continue

    return df.with_columns(new_columns)
