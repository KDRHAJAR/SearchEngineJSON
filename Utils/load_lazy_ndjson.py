import json
import polars as pl

def load_lazy_ndjson(file_path: str) -> pl.LazyFrame:
    lf = pl.scan_ndjson(file_path)
    schema = lf.collect_schema()

    def safe_serialize(x):
        try:
            if isinstance(x, list):
                return json.dumps([dict(item) if hasattr(item, "__iter__") and not isinstance(item, str) else item for item in x], ensure_ascii=False)
            elif hasattr(x, "to_dict"):
                return json.dumps(x.to_dict(as_series=False), ensure_ascii=False)
            else:
                return json.dumps(x, ensure_ascii=False)
        except Exception:
            return str(x)

    casted = []
    for col, dtype in schema.items():
        if isinstance(dtype, (pl.Struct, pl.List)):
            casted.append(
                pl.col(col).map_elements(safe_serialize, return_dtype=pl.Utf8).alias(col)
            )
        elif dtype not in (pl.Int64, pl.Float64, pl.Utf8, pl.Boolean):
            casted.append(pl.col(col).cast(pl.Utf8).alias(col))
        else:
            casted.append(pl.col(col))

    return lf.select(casted)
