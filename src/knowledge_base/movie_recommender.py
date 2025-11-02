import os
import random as rnd
from pyswip import Prolog
from src.knowledge_base.console_interattiva import prolog_console


def get_kb_path():
    """Restituisce il percorso assoluto del file cine_kb.pl, indipendentemente da dove viene eseguito."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    kb_path = os.path.join(current_dir, "cine_kb.pl")
    return kb_path


def load_kb(kb_file=None):
    if kb_file is None:
        kb_file = get_kb_path()

    if not os.path.exists(kb_file):
        raise FileNotFoundError(
            f"Knowledge Base non trovata: {kb_file}. "
            f"Eseguire prima: python src/knowledge_base/generate_kb.py"
        )

    print("Caricamento Knowledge Base Prolog...")
    prolog = Prolog()
    prolog.consult(kb_file)
    print("Knowledge Base caricata correttamente.\n")
    return prolog


def display_movie(prolog, title):
    if title[0].isdigit() and not (title.startswith("'") and title.endswith("'")):
        prolog_title = f"'{title}'"
    else:
        prolog_title = title

    query = f"directed_by({prolog_title}, D), released({prolog_title}, Y), runtime({prolog_title}, R), audience_rating({prolog_title}, A), tomatometer_rating({prolog_title}, T)."
    result = list(prolog.query(query))
    if not result:
        print(f"- {title}")
        return

    info = result[0]
    clean_title = title.strip("'")
    print(f"TITOLO: {clean_title.replace('_', ' ').title()}")
    print(f"  Regista: {info['D']}")
    print(f"  Anno: {info['Y']}  |  Durata: {info['R']} minuti")
    print(f"  Rating Pubblico: {info['A']}%  |  Tomatometer: {info['T']}%\n")


def suggest_movie(prolog):
    print("\n============================================================")
    print("SISTEMA DI RACCOMANDAZIONE BASATO SU INFERENZA LOGICA")
    print("============================================================")

    print("\nSeleziona umore:")
    print(" 1) happy")
    print(" 2) sad")
    print(" 3) excited")
    print(" 4) relaxed")
    print(" 5) thoughtful")
    print(" 6) scared")
    mood_map = {'1': 'happy', '2': 'sad', '3': 'excited', '4': 'relaxed', '5': 'thoughtful', '6': 'scared'}
    mood_choice = input("Scelta (1-6): ").strip()
    if mood_choice not in mood_map:
        print("Scelta non valida.")
        return
    mood = mood_map[mood_choice]

    print("\nSeleziona qualità minima desiderata:")
    print(" 1) excellent (>=85)")
    print(" 2) good      (>=70)")
    print(" 3) average   (>=50)")
    print(" 4) any       (qualsiasi)")
    quality_map = {'1': 'excellent', '2': 'good', '3': 'average', '4': 'any'}
    quality_choice = input("Scelta (1-4): ").strip()
    if quality_choice not in quality_map:
        print("Scelta non valida.")
        return
    quality = quality_map[quality_choice]

    try:
        runtime = int(input("\nInserisci durata massima in minuti: "))
    except ValueError:
        print("Durata non valida. Inserire un numero intero.")
        return

    print("\nRicerca film mediante predicato logico recommended_movie/4...")
    query = f"recommended_movie({mood}, {quality}, {runtime}, Title)"
    results = list(prolog.query(query))

    if not results:
        print("Nessun film soddisfa i criteri specificati.")
        return

    import random as rnd

    print(f"\nFilm raccomandati trovati: {len(results)}\n")

    titles = list({result['Title'] for result in results})
    sample_size = min(10, len(titles))
    random_titles = rnd.sample(titles, sample_size)

    for title in random_titles:
        display_movie(prolog, title)


def find_similar(prolog):
    title = input("\nInserisci titolo film (formato Prolog): ").strip().lower()
    if not title:
        return

    query = f"similar_movie({title}, X)"
    results = list(prolog.query(query))

    if not results:
        print("Nessun film simile trovato.")
        return

    print(f"\nFilm simili a {title} trovati: {len(results)}\n")

    # Rimuove duplicati e ne seleziona fino a 10 a caso
    titles = list({r['X'] for r in results})
    sample_size = min(10, len(titles))
    random_titles = rnd.sample(titles, sample_size)

    for t in random_titles:
        display_movie(prolog, t)


def movie_reccomander():
    try:
        prolog = load_kb()  # <-- ora risolve sempre il percorso assoluto
        while True:
            print("\n============================================================")
            print("MENU PRINCIPALE")
            print("============================================================")
            print("1) Raccomandazione logica")
            print("2) Cerca film simili")
            print("3) Console interattiva Prolog")
            print("0) Esci")
            choice = input("Scelta: ").strip()

            if choice == '1':
                suggest_movie(prolog)
            elif choice == '2':
                find_similar(prolog)
            elif choice == '3':
                prolog_console()
            elif choice == '0':
                print("\nTerminazione del programma.")
                break
            else:
                print("Scelta non valida. Riprovare.")
    except Exception as e:
        print(f"Errore: {e}")


if __name__ == "__main__":
    movie_reccomander()
