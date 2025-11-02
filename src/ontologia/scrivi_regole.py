from owlready2 import *
import os

def definisci_equivalenze(onto):
    """Definisce le EquivalentClass in OWLready2"""
    with onto:
        # --- CLASSI BASE ---
        class AttoreAndAutore(onto.Persona):
            equivalent_to = [onto.Attore & onto.Autore]

        class FilmConRatingAlto(onto.Film):
            equivalent_to = [
                onto.Film
                & (onto.haAudienceRating.some(int))
                & (onto.haAudienceCount.some(int))
                & (onto.haTomatometerRating.some(int))
            ]

        class FilmPocoPopolare(onto.Film):
            equivalent_to = [
                onto.Film
                & (onto.haAudienceCount.some(int))
            ]

        class FilmMoltoPopolare(onto.Film):
            equivalent_to = [
                onto.Film
                & (onto.haAudienceCount.some(int))
            ]

        class FilmHorror(onto.Film):
            equivalent_to = [
                onto.Film & (onto.haGenere.value("Horror"))
            ]

        class FilmCommedia(onto.Film):
            equivalent_to = [
                onto.Film & (onto.haGenere.value("Comedy"))
            ]

        # --- CLASSI PER DECENNIO ---
        class FilmDegliAnni80(onto.Film):
            equivalent_to = [onto.Film & (onto.haDataUscita.some(int))]

        class FilmDegliAnni90(onto.Film):
            equivalent_to = [onto.Film & (onto.haDataUscita.some(int))]

        class FilmDegliAnni00(onto.Film):
            equivalent_to = [onto.Film & (onto.haDataUscita.some(int))]

        class FilmDegliAnni10(onto.Film):
            equivalent_to = [onto.Film & (onto.haDataUscita.some(int))]

        # --- FILM CULT PER DECENNIO ---
        class FilmCultAnni80(onto.Film):
            equivalent_to = [onto.FilmConRatingAlto & onto.FilmDegliAnni80]

        class FilmCultAnni90(onto.Film):
            equivalent_to = [onto.FilmConRatingAlto & onto.FilmDegliAnni90]

        class FilmCultAnni00(onto.Film):
            equivalent_to = [onto.FilmConRatingAlto & onto.FilmDegliAnni00]

        class FilmCultAnni10(onto.Film):
            equivalent_to = [onto.FilmConRatingAlto & onto.FilmDegliAnni10]

        # --- CLASSI COMPOSTE SPECIALI ---
        class HorrorDiNicchia(onto.Film):
            equivalent_to = [
                onto.FilmHorror
                & onto.FilmPocoPopolare
                & (onto.haTomatometerRating.some(int))
            ]

        class CommedieRomanticheCult(onto.Film):
            equivalent_to = [
                onto.FilmCommedia & onto.FilmConRatingAlto
            ]


def main():
    path = "files/filmonto.owl"
    onto = get_ontology(f"file://{os.path.abspath(path)}").load()

    definisci_equivalenze(onto)

    onto.save(file=path, format="rdfxml")
    print(f"Classi equivalenti definite e ontologia aggiornata: {path}")

if __name__ == "__main__":
    main()
