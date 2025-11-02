from owlready2 import *
import pandas as pd
import os

# --- Funzione di utilità per URI ---
def safe_uri(s):
    return (
        s.strip()
        .replace(" ", "_")
        .replace('"', "")
        .replace("'", "")
        .replace("&", "and")
        .replace("#", "")
        .replace(":", "")
        .replace("/", "_")
        .replace("\\", "_")
    )

# --- Creazione dell’ontologia (TBox) ---
def crea_ontologia():
    onto = get_ontology("http://www.semanticweb.org/simoc/ontologies/2025/filmonto.owl")

    with onto:
        # CLASSI
        class Film(Thing): pass
        class Genere(Thing): pass
        class Persona(Thing): pass
        class Attore(Persona): pass
        class Autore(Persona): pass
        class Regista(Persona): pass
        class Produzione(Thing): pass

        # DATA PROPERTIES
        class haTitolo(DataProperty): domain = [Film]; range = [str]
        class haClassificazioneContenuto(DataProperty): domain = [Film]; range = [str]
        class haDataUscita(DataProperty): domain = [Film]; range = [int]
        class haDurata(DataProperty): domain = [Film]; range = [int]
        class haAudienceRating(DataProperty): domain = [Film]; range = [int]
        class haAudienceCount(DataProperty): domain = [Film]; range = [int]
        class haTomatometerRating(DataProperty): domain = [Film]; range = [int]
        class haTomatometerCount(DataProperty): domain = [Film]; range = [int]
        class haNome(DataProperty): domain = [Persona]; range = [str]
        class haNomeGenere(DataProperty): domain = [Genere]; range = [str]
        class haNomeProduzione(DataProperty): domain = [Produzione]; range = [str]

        # OBJECT PROPERTIES
        class haGenere(ObjectProperty): domain = [Film]; range = [Genere]
        class haRegista(ObjectProperty): domain = [Film]; range = [Regista]
        class haAutore(ObjectProperty): domain = [Film]; range = [Autore]
        class haAttore(ObjectProperty): domain = [Film]; range = [Attore]
        class haProduzione(ObjectProperty): domain = [Film]; range = [Produzione]

        # CLASSI DERIVATE
        class AttoreAndAutore(Persona): equivalent_to = [Attore & Autore]
        class FilmConRatingAlto(Film): pass
        class FilmPocoPopolare(Film): pass
        class FilmMoltoPopolare(Film): pass
        class FilmHorror(Film): pass
        class FilmCommedia(Film): pass
        class FilmDegliAnni80(Film): pass
        class FilmDegliAnni90(Film): pass
        class FilmDegliAnni00(Film): pass
        class FilmDegliAnni10(Film): pass
        class FilmCultAnni80(Film): pass
        class FilmCultAnni90(Film): pass
        class FilmCultAnni00(Film): pass
        class FilmCultAnni10(Film): pass
        class HorrorDiNicchia(Film): pass
        class CommedieRomanticheCult(Film): pass

    return onto

# --- Creazione degli individui (ABox) ---
def crea_individui(row, onto):
    titolo = row['movie_title'].strip()
    film_uri = f"{safe_uri(titolo)}_Film"
    film_ind = onto.Film(film_uri)

    film_ind.haTitolo = [titolo]
    film_ind.haClassificazioneContenuto = [str(row['content_rating']) if pd.notna(row['content_rating']) else ""]
    film_ind.haDataUscita = [int(row['release_year']) if pd.notna(row['release_year']) else 0]
    film_ind.haDurata = [int(row['runtime']) if pd.notna(row['runtime']) else 0]
    film_ind.haAudienceRating = [int(row['audience_rating']) if pd.notna(row['audience_rating']) else 0]
    film_ind.haAudienceCount = [int(row['audience_count']) if pd.notna(row['audience_count']) else 0]
    film_ind.haTomatometerRating = [int(row['tomatometer_rating']) if pd.notna(row['tomatometer_rating']) else 0]
    film_ind.haTomatometerCount = [int(row['tomatometer_count']) if pd.notna(row['tomatometer_count']) else 0]

    if pd.notna(row['genres']):
        for g in str(row['genres']).split(','):
            g = g.strip()
            genre_uri = safe_uri(g)
            genre_ind = onto.search_one(iri=f"*#{genre_uri}") or onto.Genere(genre_uri)
            genre_ind.haNomeGenere = [g]
            film_ind.haGenere.append(genre_ind)

    if pd.notna(row['production_company']):
        prod = row['production_company'].strip()
        prod_uri = safe_uri(prod)
        prod_ind = onto.search_one(iri=f"*#{prod_uri}") or onto.Produzione(prod_uri)
        prod_ind.haNomeProduzione = [prod]
        film_ind.haProduzione.append(prod_ind)

    if pd.notna(row['directors']):
        for r in row['directors'].split(','):
            r = r.strip()
            reg_uri = safe_uri(r)
            reg_ind = onto.search_one(iri=f"*#{reg_uri}") or onto.Regista(reg_uri)
            reg_ind.haNome = [r]
            film_ind.haRegista.append(reg_ind)

    if pd.notna(row['authors']):
        for a in row['authors'].split(','):
            a = a.strip()
            aut_uri = safe_uri(a)
            aut_ind = onto.search_one(iri=f"*#{aut_uri}") or onto.Autore(aut_uri)
            aut_ind.haNome = [a]
            film_ind.haAutore.append(aut_ind)

    if pd.notna(row['actors']):
        for a in row['actors'].split(',')[:5]:
            a = a.strip()
            att_uri = safe_uri(a)
            att_ind = onto.search_one(iri=f"*#{att_uri}") or onto.Attore(att_uri)
            att_ind.haNome = [a]
            film_ind.haAttore.append(att_ind)

# --- Main ---
def main():
    path = "files/filmonto.owl"
    onto = crea_ontologia()

    df = pd.read_csv("../dataset_rotten_tomatoes/movie_clean.csv").sample(n=200, random_state=42)
    for _, row in df.iterrows():
        crea_individui(row, onto)

    onto.save(file=path, format="rdfxml")
    print(f"Ontologia completa salvata in: {path}")

if __name__ == "__main__":
    main()
