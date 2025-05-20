import polars as pl
import json

def infer_struct_schema(example_dict):
    """Construit récursivement un schéma Struct à partir d’un dict Python."""
    fields = []
    for k, v in example_dict.items():
        if isinstance(v, dict):
            fields.append(pl.Field(k, infer_struct_schema(v)))
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            fields.append(pl.Field(k, pl.List(infer_struct_schema(v[0]))))
        else:
            fields.append(pl.Field(k, pl.Utf8))
    return pl.Struct(fields)

def decode_json_columns(df: pl.DataFrame, columns_to_decode: list[str]) -> pl.DataFrame:
    new_columns = []

    for col in columns_to_decode:
        try:
            if df[col].null_count() == df.height:
                print(f"Ignoré : '{col}' — toutes les valeurs sont nulles.")
                continue

            first_valid = df[col].drop_nulls()[0]

            # Si c'est une chaîne JSON commençant par [ ou {
            if isinstance(first_valid, str) and first_valid.strip().startswith(("{", "[")):
                parsed = json.loads(first_valid)

                if isinstance(parsed, list) and all(isinstance(e, dict) for e in parsed):
                    schema = pl.List(infer_struct_schema(parsed[0]))

                    # ✅ Correction ultime ici : créer une nouvelle Series et caster
                    parsed_series = pl.Series(
                        name=col,
                        values=[
                            json.loads(v) if isinstance(v, str) else v
                            for v in df[col]
                        ]
                    ).cast(schema).alias(col)

                    new_columns.append(parsed_series)

                elif isinstance(parsed, dict):
                    schema = infer_struct_schema(parsed)
                    decoded_series = df[col].str.json_decode().cast(schema).alias(col)
                    new_columns.append(decoded_series)

        except Exception as e:
            print(f"⚠️ Erreur dans '{col}': {e}")
            continue

    return df.with_columns(new_columns)
