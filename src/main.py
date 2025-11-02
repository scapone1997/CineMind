import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from src.ontologia.interroga_ontologia import interroga_ontologia
from src.knowledge_base.movie_recommender import movie_reccomander
from src.supervised.catboost_for_user import run_prediction_system


def display_menu():
    print("\n========================================")
    print("           CINEMIND MENU            ")
    print("========================================")
    print("Seleziona un'opzione:\n")
    print("  1) Sistema di Classificazione")
    print("  2) Knowledge Base")
    print("  3) Ontologia")
    print("  4) Esci\n")

def get_user_choice():
    return input("Inserisci il numero o il nome dell'opzione: ").strip().lower()

def main():
    while True:
        display_menu()
        scelta = get_user_choice()

        if scelta in {"1", "Sistema di previsione della propolarità di un film", "classfication", "classificazione"}:
            print("\nAvvio del sistema di classificazione...\n")
            run_prediction_system()

        elif scelta in {"2", "knowledge base", "base di conoscenza", "kb"}:
            print("\nAvvio del sistema di raccomandazione Prolog...\n")
            movie_reccomander()

        elif scelta in {"3", "ontologia", "ontology"}:
            print("\nAvvio del modulo Ontologia...\n")
            interroga_ontologia()

        elif scelta in {"4", "esci", "exit", "quit"}:
            print("\nUscita dal programma. A presto!\n")
            break

        else:
            print("\nOpzione non valida. Riprova.\n")

if __name__ == '__main__':
    main()