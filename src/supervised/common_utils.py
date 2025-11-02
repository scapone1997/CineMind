import os

import pandas as pd


def prep_base_df(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    df["audience_count"] = pd.to_numeric(df["audience_count"], errors="coerce")
    df["actors"] = df["actors"].fillna("")
    #df["directors"] = df["directors"].fillna("")
    df["production_company"] = df["production_company"].fillna("Unknown_production")
    #df["content_rating"] = df["content_rating"].fillna("Unknown_content")

    df = df.dropna(subset=["audience_count"]).reset_index(drop=True)

    df["num_actors"] = df["actors"].apply(
        lambda x: len([a.strip() for a in str(x).split(",") if a.strip()])
    )

    counts_prod = df["production_company"].value_counts()
    df.loc[df["production_company"].isin(counts_prod[counts_prod < 10].index), "production_company"] = "Other_small_productions"

    counts_dir = df["directors"].value_counts()
    df.loc[df["directors"].isin(counts_dir[counts_dir < 2].index), "directors"] = "Other_small_directors"

    threshold = df["audience_count"].quantile(0.80)  # top 20%
    df["audience_class"] = (df["audience_count"] >= threshold).astype(int)
    return df



def main():
    # path al tuo CSV
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, "../dataset_rotten_tomatoes/movie_clean.csv")
    df = prep_base_df(csv_path)


if __name__ == "__main__":
    main()
