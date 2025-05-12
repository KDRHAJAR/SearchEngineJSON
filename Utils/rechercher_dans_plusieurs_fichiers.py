import json
from typing import List

import polars as pl
from Utils.array_json_vers_ndjson import array_json_vers_ndjson
from Utils.build_filter_expression import build_filter_expression
from Utils.load_lazy_ndjson import load_lazy_ndjson


def rechercher_dans_plusieurs_fichiers(json_files: List[str], filters: List[dict]) -> pl.LazyFrame:



    all_lazyframes = []

    for json_file in json_files:
        ndjson_file = json_file.replace(".json", ".ndjson")
        array_json_vers_ndjson(json_file)

        lf = load_lazy_ndjson(ndjson_file)
        available_columns = list(load_lazy_ndjson(ndjson_file).collect_schema().keys())
        filter_expr = build_filter_expression(filters, available_columns)
        filtered = lf.filter(filter_expr)

        all_lazyframes.append(filtered)

    return pl.concat(all_lazyframes)

