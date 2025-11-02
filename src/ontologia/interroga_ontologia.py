import os
from owlready2 import get_ontology


OWL_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "files",
    "inferred_ontology.owl"
)


def load_ontology():
    if not os.path.exists(OWL_FILE):
        print(f"File OWL non trovato: {OWL_FILE}")
        return None
    return get_ontology(f"file://{OWL_FILE}").load()


def display_ontology_menu():
    print("\n----------------------------------------")
    print("         INTERROGAZIONE ONTOLOGIA       ")
    print("----------------------------------------")
    print("Scegli una categoria da esplorare:\n")
    print("  1) Attori che hanno lavorato come sceneggiatori")
    print("  2) Film Cult Anni '90")
    print("  3) Film Cult Anni '00")
    print("  4) Film Cult Anni '10")
    print("  5) Horror di nicchia")
    print("  6) Commedie romantiche cult")
    print("  7) Torna al menu principale\n")


def get_user_choice():
    return input("Inserisci il numero o il nome della categoria: ").strip().lower()


def query_films_by_class(class_name):
    onto = load_ontology()
    if not onto:
        return

    film_class = onto.search_one(iri=f"*{class_name}")
    if not film_class:
        print(f"Classe '{class_name}' non trovata nell'ontologia.")
        return

    instances = list(film_class.instances())
    if not instances:
        print(f"Nessun film trovato per la classe '{class_name}'.")
        return

    print(f"\n{class_name} presenti nell'ontologia:\n")
    for film in instances:
        titolo = getattr(film, "haTitolo", [film.name])[0]
        anno = getattr(film, "haDataUscita", ["Anno non disponibile"])[0]
        print(f"- {titolo} ({anno})")


def query_author_actor(class_name):
    onto = load_ontology()
    if not onto:
        return

    cls = onto.search_one(iri=f"*{class_name}")
    if not cls:
        print(f"Classe '{class_name}' non trovata nell'ontologia.")
        return

    individui = list(cls.instances())
    if not individui:
        print("Nessun individuo trovato.")
        return

    print(f"\nPersone appartenenti alla classe '{class_name}':\n")
    for persona in individui:
        nome = getattr(persona, "haNome", [persona.name])[0]
        ruolo = getattr(persona, "haRuolo", ["Ruolo non disponibile"])[0]
        print(f"- {nome} ({ruolo})")


def interroga_ontologia():
    while True:
        display_ontology_menu()
        scelta = get_user_choice()

        if scelta in {"1", "attore e autore", "attori e autori"}:
            query_author_actor("AttoreAndAutore")
        elif scelta in {"2", "film cult anni 90", "anni 90"}:
            query_films_by_class("FilmCultAnni90")
        elif scelta in {"3", "film cult anni 00", "anni 00"}:
            query_films_by_class("FilmCultAnni00")
        elif scelta in {"4", "film cult anni 10", "anni 10"}:
            query_films_by_class("FilmCultAnni10")
        elif scelta in {"5", "horror di nicchia", "horror"}:
            query_films_by_class("HorrorDiNicchia")
        elif scelta in {"6", "commedie romantiche", "commedia romantica", "commedie"}:
            query_films_by_class("CommedieRomanticheCult")
        elif scelta in {"7", "torna", "indietro", "menu"}:
            print("\nRitorno al menu principale...\n")
            break
        else:
            print("\nOpzione non valida. Riprova.\n")

if __name__ == "__main__":
    interroga_ontologia()
