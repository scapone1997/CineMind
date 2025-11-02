import os
from pyswip import Prolog

def prolog_console():
    kb_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cine_kb.pl")

    if not os.path.exists(kb_path):
        print(f"Knowledge Base non trovata: {kb_path}")
        return

    prolog = Prolog()
    prolog.consult(kb_path)
    print("KB caricata. Console interattiva Prolog avviata.")
    print("Scrivi una query Prolog e premi INVIO. Scrivi 'exit' per uscire.")
    print("Esempi: same_director(inception, X).   actor_worked_with_director(leonardo_dicaprio, R, F).")

    while True:
        query = input("\n?- ")  # stile Prolog
        if query.lower() in ["exit", "quit", "q", "stop"]:
            print("Uscita dalla console.")
            break

        # Assicuriamoci che la query termini con un punto
        if not query.strip().endswith("."):
            query = query.strip() + "."

        try:
            results = list(prolog.query(query))
            if results:
                seen = set()
                for r in results:
                    # Convertiamo il dict in tuple per poterlo usare in un set
                    item = tuple(r.items())
                    if item not in seen:
                        seen.add(item)
                        print(r)
            else:
                print("false.")
        except Exception as e:
            print(f"Errore nella query: {e}")

if __name__ == "__main__":
    prolog_console()
