import pandas as pd

# === FUNZIONI DI SUPPORTO ===

# Restituisce il numero totale di righe nel DataFrame
def count_rows(df):
    return len(df)

# Conta i titoli di film vuoti o nulli nella colonna 'movie_title'
def count_empty_movie_titles(df):
    return df['movie_title'].isna().sum() + df['movie_title'].apply(lambda x: isinstance(x, str) and x.strip() == '').sum()

# Conta le righe duplicate
def count_duplicate_rows(df):
    return df.duplicated().sum()

# Conta le occorrenze di ciascuna classe in una colonna (inclusi NaN)
def count_column_classes(df, column_name):
    if column_name not in df.columns:
        raise ValueError(f"Colonna '{column_name}' non trovata nel DataFrame.")
    return df[column_name].value_counts(dropna=False)

# Conta i valori nulli o stringhe vuote in una colonna
def count_null_or_empty_column(df, column_name):
    if column_name not in df.columns:
        raise ValueError(f"Colonna '{column_name}' non trovata nel DataFrame.")
    return df[column_name].isna().sum() + df[column_name].apply(lambda x: isinstance(x, str) and x.strip() == '').sum()


def explore_dataset():
    # === CARICAMENTO FILE ORIGINALE ===
    dfMovie = pd.read_csv("../dataset_rotten_tomatoes/movies.csv")

    # === ANALISI BASE ===
    print("=" * 40)
    print("ANALISI DATASET MOVIES")
    print("=" * 40)
    print(f"Numero di righe: {count_rows(dfMovie)}")
    print(f"Righe duplicate (intere): {count_duplicate_rows(dfMovie)}")
    print(f"Righe nulle o vuote in 'movie_title': {count_empty_movie_titles(dfMovie)}\n")

    print("Classi 'content_rating' e occorrenze:")
    print(count_column_classes(dfMovie, 'content_rating'), "\n")
    print(f"Righe nulle o vuote in 'runtime': {count_null_or_empty_column(dfMovie, 'runtime')}")

    # === RIMOZIONE RIGHE CON VALORI FONDAMENTALI NULLI ===
    dfMovie_clean = dfMovie.dropna(subset=[
        'directors', 'genres',
        'audience_rating', 'audience_count',
        'tomatometer_rating', 'tomatometer_count'
    ]).copy()

    # === CORREZIONE DELLA COLONNA 'audience_status' ===
    dfMovie_clean['audience_status'] = dfMovie_clean.apply(
        lambda row: 'Upright' if pd.isna(row['audience_status']) and row['audience_rating'] >= 60
        else 'Spilled' if pd.isna(row['audience_status']) and row['audience_rating'] < 60
        else row['audience_status'],
        axis=1
    )

    # === IMPUTAZIONE DELLA MEDIA NELLA COLONNA 'runtime' ===
    media_runtime = dfMovie_clean['runtime'].mean()
    dfMovie_clean['runtime'] = dfMovie_clean['runtime'].fillna(media_runtime)

    # === ESTRAZIONE E IMPUTAZIONE ANNO DI USCITA ===
    dfMovie_clean['release_year'] = pd.to_datetime(dfMovie_clean['original_release_date'], errors='coerce').dt.year
    median_year = int(dfMovie_clean['release_year'].median())
    dfMovie_clean['release_year'] = dfMovie_clean['release_year'].fillna(median_year).astype(int)
    dfMovie_clean = dfMovie_clean.drop(columns=['original_release_date'])

    # === STAMPA STATISTICHE FINALI ===
    print("=" * 40)
    print("ANALISI DATASET MOVIES_CLEAN DOPO IMPUTAZIONE")
    print("=" * 40)
    print(f"Numero di righe dfMovie_clean: {count_rows(dfMovie_clean)}")
    print(f"Righe nulle in 'directors': {count_null_or_empty_column(dfMovie_clean, 'directors')}")
    print(f"Righe nulle in 'genres': {count_null_or_empty_column(dfMovie_clean, 'genres')}")
    print(f"Righe nulle in 'audience_rating': {count_null_or_empty_column(dfMovie_clean, 'audience_rating')}")
    print(f"Righe nulle in 'audience_count': {count_null_or_empty_column(dfMovie_clean, 'audience_count')}")
    print(f"Righe nulle in 'audience_status': {count_null_or_empty_column(dfMovie_clean, 'audience_status')}")
    print(f"Righe nulle in 'tomatometer_rating': {count_null_or_empty_column(dfMovie_clean, 'tomatometer_rating')}")
    print(f"Righe nulle in 'tomatometer_count': {count_null_or_empty_column(dfMovie_clean, 'tomatometer_count')}")
    print(f"Righe nulle in 'runtime': {count_null_or_empty_column(dfMovie_clean, 'runtime')}")
    print(f"Righe nulle in 'release_year': {dfMovie_clean['release_year'].isna().sum()}")

    # === SALVATAGGIO SU FILE ===
    dfMovie_clean.to_csv("../dataset_rotten_tomatoes/movie_clean.csv", index=False)
    print("\n✅ File salvato: movie_clean.csv")


if __name__ == '__main__':
    explore_dataset()
