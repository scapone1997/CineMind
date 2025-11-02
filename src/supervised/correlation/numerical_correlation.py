import os
import seaborn as sns
import matplotlib.pyplot as plt
from src.supervised.common_utils import prep_base_df
import matplotlib.pyplot as plt
import seaborn as sns


def main():
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, "../../dataset_rotten_tomatoes/movie_clean.csv")

    df = prep_base_df(csv_path)
    mean_per_class = df.groupby("audience_class")["num_actors"].mean().reset_index()

    plt.figure(figsize=(6, 4))
    sns.barplot(data=mean_per_class, x="audience_class", y="num_actors")
    plt.title("Numero medio di attori per classe di popolarità")
    plt.xlabel("Classe (0 = non popolare, 1 = popolare)")
    plt.ylabel("Numero medio di attori")
    plt.show()


if __name__ == "__main__":
    main()
