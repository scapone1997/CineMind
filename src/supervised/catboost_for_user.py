import json
import os
from catboost import CatBoostClassifier
from src.supervised.common_utils import prep_base_df


# === Carica iperparametri dal file JSON ===
def load_best_params():
    current_dir = os.path.dirname(__file__)
    params_path = os.path.join(current_dir, "best_catboost_params.json")
    with open(params_path, "r") as f:
        best_params = json.load(f)
    # Aggiungo i parametri obbligatori che non sono nella griglia
    best_params["verbose"] = 0
    best_params["random_state"] = 42
    return best_params

# === Carica e addestra il modello una volta sola ===
def load_catboost_model():
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, "../dataset_rotten_tomatoes/movie_clean.csv")
    df = prep_base_df(csv_path)

    cat_cols = ["production_company", "directors", "content_rating"]
    num_cols = ["num_actors"]
    target_col = "audience_class"

    X = df[cat_cols + num_cols]
    y = df[target_col]

    # Carica iperparametri ottimali dal JSON
    best_params = load_best_params()
    #print("Iperparametri caricati dal file JSON:", best_params)

    model = CatBoostClassifier(**best_params)
    model.fit(X, y, cat_features=[0, 1, 2])
    return model, cat_cols, num_cols

# === Funzione di previsione interattiva ===
def run_prediction_system():
    print("\n=== SISTEMA DI PREVISIONE CON CATBOOST ===")

    model, cat_cols, num_cols = load_catboost_model()

    # Input utente
    user_data = {}
    user_data["production_company"] = input("Inserisci la casa di produzione: ").strip()
    user_data["directors"] = input("Inserisci il nome del regista: ").strip()
    user_data["content_rating"] = input("Inserisci il content rating (es. PG-13, R): ").strip()
    user_data["num_actors"] = int(input("Inserisci il numero di attori nel cast: "))

    import pandas as pd
    X_new = pd.DataFrame([user_data])

    prob = model.predict_proba(X_new)[0]
    print(f"\nProbabilità classe 0 (bassa popolarità): {prob[0]:.4f}")
    print(f"Probabilità classe 1 (alta popolarità): {prob[1]:.4f}")

if __name__ == "__main__":
    run_prediction_system()