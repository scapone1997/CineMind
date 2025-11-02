import pandas as pd

from explore_movie import count_column_classes, count_null_or_empty_column, count_duplicate_rows, \
    count_rows


def movie_clean():
    # Caricamento del file clean
    df_clean = pd.read_csv("../dataset_rotten_tomatoes/movie_clean.csv")

    print("=" * 40)
    print("ANALISI movie_clean.csv")
    print("=" * 40)

    print(f"Numero di righe: {count_rows(df_clean)}")
    print(f"Righe duplicate: {count_duplicate_rows(df_clean)}\n")

    # Colonne da controllare
    colonne_da_verificare = [
        'movie_title', 'content_rating', 'tomatometer_rating', 'tomatometer_count',
        'audience_status', 'audience_rating', 'audience_count',
        'tomatometer_top_critics_count', 'tomatometer_fresh_critics_count',
        'tomatometer_status'
    ]

    for col in colonne_da_verificare:
        print(f"Valori nulli o vuoti in '{col}': {count_null_or_empty_column(df_clean, col)}")

    # Controlli aggiuntivi: colonne fondamentali per il sistema di raccomandazione
    print("\nControlli su colonne semantiche chiave:")

    # Verifica valori nulli o vuoti in 'directors'
    print(f"Valori nulli o vuoti in 'directors': {count_null_or_empty_column(df_clean, 'directors')}")

    # Verifica valori nulli o vuoti in 'authors'
    print(f"Valori nulli o vuoti in 'authors': {count_null_or_empty_column(df_clean, 'authors')}")

    # Verifica valori nulli o vuoti in 'actors'
    print(f"Valori nulli o vuoti in 'actors': {count_null_or_empty_column(df_clean, 'actors')}")

    # Verifica valori nulli o vuoti in 'genres'
    print(f"Valori nulli o vuoti in 'genres': {count_null_or_empty_column(df_clean, 'genres')}")

    print(f"Valori nulli o vuoti in 'production_company': {count_null_or_empty_column(df_clean, 'production_company')}")

    print(f"Valori nulli o vuoti in 'content_rating': {count_null_or_empty_column(df_clean, 'content_rating')}")


    # Conta i film per casa di produzione che hanno piu di 10
    counts_over_10 = df_clean["production_company"].value_counts()
    counts_over_10 = counts_over_10[counts_over_10 > 10]
    #counts_over_10.to_csv("case_produzione_over_10.csv")

    print(f"\nCase di produzione e relativo conteggio film 'production_company':{counts_over_10}")

    # Conta i registi e filtra quelli con più di 10 film
    counts_directors_over_2 = df_clean["directors"].value_counts()
    counts_directors_over_2 = counts_directors_over_2[counts_directors_over_2 > 2]

    # Salva su CSV
    #counts_directors_over_2.to_csv("registi_over_2.csv")

    # Stampa
    print(f"\nRegisti e relativo conteggio film 'directors':{counts_directors_over_2}")

    # Analisi di classi
    print("\nClassi in 'content_rating':")
    print(count_column_classes(df_clean, 'content_rating'), "\n")

    print("Classi in 'audience_status':")
    print(count_column_classes(df_clean, 'audience_status'), "\n")

    print("Classi in 'tomatometer_status':")
    print(count_column_classes(df_clean, 'tomatometer_status'), "\n")

    # Correlazioni sospette audience_status vs rating
    sospetti_1 = df_clean[(df_clean['audience_rating'] >= 60) & (df_clean['audience_status'] == 'Spilled')]
    sospetti_2 = df_clean[(df_clean['audience_rating'] < 60) & (df_clean['audience_status'] == 'Upright')]

    print(f"Spilled ma rating ≥ 60: {len(sospetti_1)}")
    print(f"Upright ma rating < 60: {len(sospetti_2)}")

    # 🔍 Numero di film con lo stesso titolo (possibili remake)
    titoli_duplicati = df_clean['movie_title'].value_counts()
    titoli_con_remake = titoli_duplicati[titoli_duplicati > 1]
    print(f"\nNumero di titoli con uno o più remake: {len(titoli_con_remake)}")
    if not titoli_con_remake.empty:
        print("Esempi di titoli duplicati:")
        print(titoli_con_remake.head())



if __name__ == '__main__':
    movie_clean()
