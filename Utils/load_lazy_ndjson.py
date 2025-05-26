import json
import polars as pl

def load_lazy_ndjson(file_path: str) -> pl.LazyFrame:
    """cette focntion a pour but de faire un prétraitement en mode lazy:
        les colonnes ndjson complex sont formatées
         safe_serialize() permet de formatée une seule colonne
    """
    lf = pl.scan_ndjson(file_path)
    #je recupère le schema du fichier
    #ici execute
    schema = lf.collect_schema()
    print(schema)


    def safe_serialize(colonne):
        """traitement des colonnes complexes"""
        try:
            if isinstance(colonne, pl.Series):
                print("colonne", colonne)
                return json.dumps(colonne.to_list(), ensure_ascii=False)
            elif isinstance(colonne, list):
                print("list colonne", colonne)
                return json.dumps([dict(item) if hasattr(item, "__iter__") and not isinstance(item, str) else item for item in colonne], ensure_ascii=False)
            elif hasattr(colonne, "to_dict"):
                print("dic colonne", colonne)
                return json.dumps(colonne.to_dict(as_series=False), ensure_ascii=False)
            else:
                print("else colonne", colonne)
                return json.dumps(colonne, ensure_ascii=False)
        except Exception:
            print(f"je suis là :{colonne}")
            return str(colonne)

    casted = []
    for col, dtype in schema.items():
        if isinstance(dtype, (pl.Struct, pl.List)):
            casted.append(
                pl.col(col).map_elements(safe_serialize, return_dtype=pl.Utf8).alias(col)
            )
        elif dtype not in (pl.Int64, pl.Float64, pl.Utf8, pl.Boolean):
        #pour les types qui ne sont pas a polars
            casted.append(pl.col(col).cast(pl.Utf8).alias(col))
        else:
            casted.append(pl.col(col))

    #je mets toute ma data dans un lazyframe apres les transformations des champs complexes
    return lf.select(casted)
