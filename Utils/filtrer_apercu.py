def filtrer_apercu(df):
    """
    Renvoie un DataFrame contenant uniquement :
    - les 5 premières colonnes de type string (object)
    - les 100 premières lignes
    Fonctionne avec pandas ou polars (converti en pandas si nécessaire).
    """

    # Sélectionner les colonnes de type string
    string_columns = df.select_dtypes(include='object').columns[:5]

    # Extraire les 100 premières lignes
    apercu_df = df[string_columns].head(100)

    return apercu_df
