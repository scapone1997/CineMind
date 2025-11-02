import json
import os
import numpy as np
from catboost import CatBoostClassifier
from sklearn.metrics import log_loss, roc_auc_score, average_precision_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, RepeatedStratifiedKFold

from src.supervised.common_utils import prep_base_df


def main():
    # === Path dataset ===
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, "../dataset_rotten_tomatoes/movie_clean.csv")
    df = prep_base_df(csv_path)

    # === Feature e target ===
    cat_cols = ["production_company", "directors", "content_rating"]
    num_cols = ["num_actors"]
    target_col = "audience_class"

    X = df[cat_cols + num_cols]
    y = df[target_col]

    print(f"Dataset: {len(df)} samples")
    print(f"Class distribution: {y.value_counts(normalize=True).to_dict()}")
    print(f"Baseline Log Loss: 0.5004")

    # === Definizione modello CatBoost ===
    cat_model = CatBoostClassifier(
        verbose=0,
        random_state=42
    )

    # === Griglia iperparametri ===
    param_grid = {
        "iterations": [50, 100],  # ← Ridotto da [100, 200]
        "depth": [3, 4],  # ← Ridotto da [4, 6]
        "learning_rate": [0.05, 0.1],  # ← Ridotto da [0.1, 0.2]
        "l2_leaf_reg": [3, 5, 7],  # ← AGGIUNTO (regolarizzazione L2)
        "min_data_in_leaf": [20, 50]  # ← AGGIUNTO (minimo dati per foglia)
    }

    # === CV annidata ===
    outer_cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=42)
    inner_cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)

    # SOLO metriche probabilistiche
    log_loss_out = []
    log_loss_in = []
    auc_out = []
    auc_in = []
    aucpr_out = []
    aucpr_in = []

    best_params_list = []  # lista per salvare i best params dei fold

    for fold, (train_idx, test_idx) in enumerate(outer_cv.split(X, y), 1):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        # Grid search - ottimizza Log Loss
        grid = GridSearchCV(
            estimator=cat_model,
            param_grid=param_grid,
            cv=inner_cv,
            scoring="neg_log_loss",
            n_jobs=-1,
            verbose=0
        )
        grid.fit(X_train, y_train, cat_features=[0, 1, 2])

        # SALVA GLI IPERPARAMETRI MIGLIORI
        best_params = grid.best_params_
        best_params_list.append(best_params)
        print(f"Fold {fold}: {best_params}")

        best_model = grid.best_estimator_

        # OUT-OF-SAMPLE
        y_proba_out = best_model.predict_proba(X_test)[:, 1]
        log_loss_out.append(log_loss(y_test, y_proba_out))
        auc_out.append(roc_auc_score(y_test, y_proba_out))
        aucpr_out.append(average_precision_score(y_test, y_proba_out))

        # IN-SAMPLE (per check overfitting)
        y_proba_in = best_model.predict_proba(X_train)[:, 1]
        log_loss_in.append(log_loss(y_train, y_proba_in))
        auc_in.append(roc_auc_score(y_train, y_proba_in))
        aucpr_in.append(average_precision_score(y_train, y_proba_in))

        # print(f"Fold {fold:2d}/15 - Log Loss: {log_loss_out[-1]:.4f} | AUC: {auc_out[-1]:.3f}")

    # Trova l'insieme di iperparametri più frequente
    from collections import Counter
    params_tuple_list = [tuple(sorted(p.items())) for p in best_params_list]
    common_params = Counter(params_tuple_list).most_common(1)[0][0]
    best_overall_params = dict(common_params)

    # Salva su file
    with open("best_catboost_params.json", "w") as f:
        json.dump(best_overall_params, f, indent=4)

    print("\n=== MIGLIORI IPERPARAMETRI FINALI (SALVATI SU FILE) ===")
    print(best_overall_params)

    # === RISULTATI FINALI ===
    print("\n" + "=" * 60)
    print("=== CatBoost ===")
    print("=" * 60)

    print("\nOUT-OF-SAMPLE (metrica per selezione modello):")
    print(f"  Log Loss: {np.mean(log_loss_out):.4f} ± {np.std(log_loss_out):.4f}  ← METRICA PRINCIPALE")
    print(f"  AUC-ROC:  {np.mean(auc_out):.4f} ± {np.std(auc_out):.4f}")
    print(f"  AUC-PR:   {np.mean(aucpr_out):.4f} ± {np.std(aucpr_out):.4f}")

    print("\nIN-SAMPLE (check overfitting):")
    print(f"  Log Loss: {np.mean(log_loss_in):.4f} ± {np.std(log_loss_in):.4f}")
    print(f"  AUC-ROC:  {np.mean(auc_in):.4f} ± {np.std(auc_in):.4f}")
    print(f"  AUC-PR:   {np.mean(aucpr_in):.4f} ± {np.std(aucpr_in):.4f}")

    print("\nOVERFITTING GAP:")
    gap_ll = np.mean(log_loss_in) - np.mean(log_loss_out)
    gap_auc = np.mean(auc_in) - np.mean(auc_out)
    gap_aucpr = np.mean(aucpr_in) - np.mean(aucpr_out)
    print(f"  Log Loss: {gap_ll:+.4f} {'OVERFITTING' if gap_ll < -0.05 else 'OK'}")
    print(f"  AUC-ROC:  {gap_auc:+.4f}")
    print(f"  AUC-PR:   {gap_aucpr:+.4f}")

    print("\nCONFRONTO CON BASELINE:")
    baseline = 0.5004
    improvement = (baseline - np.mean(log_loss_out)) / baseline * 100
    print(f"  Baseline:      {baseline:.4f}")
    print(f"  CatBoost:      {np.mean(log_loss_out):.4f}")
    print(f"  Miglioramento: {improvement:+.1f}%")


if __name__ == "__main__":
    main()