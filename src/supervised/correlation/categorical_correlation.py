import os
import matplotlib.pyplot as plt
from src.supervised.common_utils import prep_base_df


def plot_positive_rate(df, col, target="audience_class", top_k=15):
    """
    Mostra un barplot con la % di classe positiva (1) per le categorie più frequenti.
    """
    # considera solo le top categorie più frequenti
    top_categories = df[col].value_counts().head(top_k).index
    df_filtered = df[df[col].isin(top_categories)]

    positive_rate = (
        df_filtered.groupby(col)[target]
        .mean()
        .sort_values(ascending=False) * 100
    )

    plt.figure(figsize=(10, 6))
    positive_rate.plot(kind="barh", color="skyblue")
    plt.xlabel("% Classe 1 (alta popolarità)")
    plt.ylabel(col)
    plt.title(f"% di audience_class=1 per {col} (Top {top_k})")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.show()


def main():
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, "../../dataset_rotten_tomatoes/movie_clean.csv")

    df = prep_base_df(csv_path)

    cat_cols = ["production_company", "directors", "content_rating"]
    for col in cat_cols:
        plot_positive_rate(df, col, target="audience_class", top_k=15)


if __name__ == "__main__":
    main()
