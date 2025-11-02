import os
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score

from src.supervised.common_utils import prep_base_df

def main():
    # === Path dataset ===
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, "../dataset_rotten_tomatoes/movie_clean.csv")
    df = prep_base_df(csv_path)

    # Target
    target_col = "audience_class"
    y = df[target_col]

    # Distribuzione classi
    class_dist = y.value_counts(normalize=True).to_dict()
    p1 = y.mean()  # proporzione classe 1
    p1 = np.clip(p1, 1e-6, 1 - 1e-6)  # evita log(0)

    # Log loss teorica basata sulla distribuzione reale
    theoretical_logloss = -(p1 * np.log(p1) + (1 - p1) * np.log(1 - p1))

    print("\n" + "=" * 60)
    print("=== BASELINE TEORICA (in base alla distribuzione reale) ===")
    print("=" * 60)
    print(f"Distribuzione classi: {class_dist}")
    print(f"Predizione costante p1={p1:.4f}")
    print(f"Log Loss teorica: {theoretical_logloss:.4f}")

    # === Aggiungi qui le metriche AUC ===
    y_pred_proba = np.full_like(y, fill_value=p1, dtype=float)
    auc_roc = roc_auc_score(y, y_pred_proba)
    auc_pr = average_precision_score(y, y_pred_proba)

    print(f"AUC-ROC teorica: {auc_roc:.4f}")
    print(f"AUC-PR teorica:  {auc_pr:.4f}")
    # === Fine blocco aggiunto ===



    print("=" * 60)
    print(f"I tuoi modelli devono avere Log Loss < {theoretical_logloss:.4f}")
    print("=" * 60)

if __name__ == "__main__":
    main()
