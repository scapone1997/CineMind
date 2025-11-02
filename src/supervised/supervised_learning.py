import os

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score, average_precision_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from src.supervised.common_utils import prep_base_df

def nested_cv_model(X, y, preproc, clf, param_grid):
    """
    Nested CV focalizzato su metriche probabilistiche.
    Ottimizza e valuta solo Log Loss e AUC-ROC.
    """
    pipe = Pipeline([("preproc", preproc), ("clf", clf)])

    # Outer loop = test set (misura generalizzazione)
    outer_cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=42)
    # Inner loop = validation set (selezione iperparametri)
    inner_cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)

    # Solo metriche probabilistiche
    log_loss_out = []
    log_loss_in = []
    auc_out = []
    auc_in = []
    aucpr_out = []
    aucpr_in = []

    for fold, (train_idx, test_idx) in enumerate(outer_cv.split(X, y), 1):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        # Grid search - OTTIMIZZA LOG LOSS
        grid = GridSearchCV(
            pipe,
            param_grid,
            cv=inner_cv,
            scoring="neg_log_loss", #per minimizzare log-loss devo massimizzare il negativo della log loss
            n_jobs=-1,
            verbose=0
        )
        grid.fit(X_train, y_train)
        best_model = grid.best_estimator_

        # OUT-OF-SAMPLE
        y_proba_out = best_model.predict_proba(X_test)[:, 1]
        log_loss_out.append(log_loss(y_test, y_proba_out))
        auc_out.append(roc_auc_score(y_test, y_proba_out))
        aucpr_out.append(average_precision_score(y_test, y_proba_out))

        # IN-SAMPLE (check overfitting)
        y_proba_in = best_model.predict_proba(X_train)[:, 1]
        log_loss_in.append(log_loss(y_train, y_proba_in))
        auc_in.append(roc_auc_score(y_train, y_proba_in))
        aucpr_in.append(average_precision_score(y_train, y_proba_in))

        # Progress per modelli lenti
        if fold % 5 == 0:
            print(f"  Fold {fold:2d}/15 completato")

    return {
        "log_loss_out": log_loss_out,
        "auc_out": auc_out,
        "aucpr_out": aucpr_out,
        "log_loss_in": log_loss_in,
        "auc_in": auc_in,
        "aucpr_in": aucpr_in
    }


def main():
    # Path dataset
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, "../dataset_rotten_tomatoes/movie_clean.csv")
    df = prep_base_df(csv_path)

    # Feature e target
    cat_cols = ["production_company", "directors", "content_rating"]
    num_cols = ["num_actors"]
    target_col = "audience_class"

    X = df[cat_cols + num_cols]
    y = df[target_col]

    print(f"Dataset: {len(df)} samples")
    print(f"Class distribution: {y.value_counts(normalize=True).to_dict()}")
    print(f"Baseline Log Loss: 0.5004\n")

    # Preprocessing standard (per tutti tranne LogisticRegression)
    preproc_standard = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
        ("num", "passthrough", num_cols),
    ])

    # Preprocessing con scaling (per LogisticRegression)
    preproc_scaled = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
        ("num", StandardScaler(), num_cols),
    ])

    # Definizione modelli con regolarizzazione
    models = {
        "DecisionTree": (
            DecisionTreeClassifier(
                random_state=42,        # garantisce riproducibilità
                criterion="entropy",    # usa entropia per scegliere gli split (più sensibile alle classi sbilanciate)
            ),
            preproc_standard,
            {
                "clf__max_depth": [5, 8, 12],               # profondità massima dell'albero (limita la complessità)
                "clf__min_samples_split": [20, 50, 100],    # numero minimo di campioni per effettuare uno split (valori alti riducono l’overfitting)
                "clf__min_samples_leaf": [10, 20, 30],      # minimo di campioni per foglia terminale (maggiore stabilità e generalizzazione)
            }
        ),
        "XGBoost": (
            XGBClassifier(
                eval_metric="logloss",  # ottimizza la log loss (coerente col tuo obiettivo probabilistico)
                tree_method="hist",     # metodo rapido per costruire gli alberi
                device="cpu",           # utilizzo CPU
                random_state=42,        # riproducibilità
                n_jobs=-1               # usa tutti i core disponibili
            ),
            preproc_standard,
            {
                "clf__n_estimators": [100, 200],    # numero di alberi del boosting (più alberi = modello più complesso)
                "clf__max_depth": [3, 5],           # profondità massima degli alberi (controlla l’overfitting)
                "clf__learning_rate": [0.05, 0.1],  # passo di apprendimento (più basso = apprendimento più stabile)
                "clf__reg_alpha": [0.1, 0.5],       # regolarizzazione L1 (sparsità, riduce feature inutili)
                "clf__reg_lambda": [0.1, 0.5],      # regolarizzazione L2 (stabilizza i pesi, riduce overfitting)
            }
        ),
        "LogisticRegression": (
            LogisticRegression(
                penalty='l2',       # applica regolarizzazione L2 (riduce overfitting)
                solver='lbfgs',     # algoritmo di ottimizzazione adatto a problemi binari con regolarizzazione
                max_iter=5000,      # numero massimo di iterazioni per assicurare la convergenza
            ),
            preproc_scaled,
            {
                'clf__C': [0.001, 0.01, 0.1, 1],            # inverso della regolarizzazione: valori piccoli = più regolarizzazione
                'clf__class_weight': ['balanced', None],    # bilanciamento automatico delle classi per dataset sbilanciato
            }
        )
    }

    # Raccolta risultati per confronto finale
    all_results = {}

    # Esecuzione Nested CV
    for name, (clf, preproc, param_grid) in models.items():
        print("=" * 60)
        print(f"=== {name} ===")
        print("=" * 60)

        results = nested_cv_model(X, y, preproc, clf, param_grid)
        all_results[name] = results

        # Output risultati
        print(f"\nOUT-OF-SAMPLE:")
        print(
            f"  Log Loss: {np.mean(results['log_loss_out']):.4f} ± {np.std(results['log_loss_out']):.4f}  ← METRICA PRINCIPALE")
        print(f"  AUC-ROC:  {np.mean(results['auc_out']):.4f} ± {np.std(results['auc_out']):.4f}")
        print(f"  AUC-PR:   {np.mean(results['aucpr_out']):.4f} ± {np.std(results['aucpr_out']):.4f}")

        print(f"\nIN-SAMPLE:")
        print(f"  Log Loss: {np.mean(results['log_loss_in']):.4f} ± {np.std(results['log_loss_in']):.4f}")
        print(f"  AUC-ROC:  {np.mean(results['auc_in']):.4f} ± {np.std(results['auc_in']):.4f}")
        print(f"  AUC-PR:   {np.mean(results['aucpr_in']):.4f} ± {np.std(results['aucpr_in']):.4f}")

        print(f"\nOVERFITTING GAP:")
        gap_ll = np.mean(results['log_loss_in']) - np.mean(results['log_loss_out'])
        gap_auc = np.mean(results['auc_in']) - np.mean(results['auc_out'])
        gap_aucpr = np.mean(results['aucpr_in']) - np.mean(results['aucpr_out'])
        print(f"  Log Loss: {gap_ll:+.4f} {'OVERFITTING' if gap_ll < -0.05 else 'OK'}")
        print(f"  AUC-ROC:  {gap_auc:+.4f}")
        print(f"  AUC-PR:   {gap_aucpr:+.4f}")

        print(f"\nCONFRONTO CON BASELINE:")
        baseline = 0.5004
        improvement = (baseline - np.mean(results['log_loss_out'])) / baseline * 100
        print(f"  Baseline:      {baseline:.4f}")
        print(f"  {name:14s}: {np.mean(results['log_loss_out']):.4f}")
        print(f"  Miglioramento: {improvement:+.1f}%")


if __name__ == "__main__":
    main()