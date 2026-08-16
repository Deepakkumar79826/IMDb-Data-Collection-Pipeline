from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def create_visualizations(
    imdb_df: pd.DataFrame,
    sampled_df: pd.DataFrame,
    omdb_df: pd.DataFrame,
    figures_dir: Path,
):
    figures_dir.mkdir(parents=True, exist_ok=True)

    # 1. Original sentiment distribution
    plt.figure(figsize=(7, 5))
    sns.countplot(data=imdb_df, x="sentiment")
    plt.title("Original IMDb Sentiment Distribution")
    plt.xlabel("Sentiment")
    plt.ylabel("Number of Reviews")
    plt.tight_layout()
    plt.savefig(figures_dir / "sentiment_distribution.png", dpi=150)
    plt.close()

    # 2. Sampled sentiment distribution
    plt.figure(figsize=(7, 5))
    sns.countplot(data=sampled_df, x="sentiment")
    plt.title("Stratified Sample Sentiment Distribution")
    plt.xlabel("Sentiment")
    plt.ylabel("Number of Reviews")
    plt.tight_layout()
    plt.savefig(figures_dir / "sampled_sentiment_distribution.png", dpi=150)
    plt.close()

    if not omdb_df.empty:
        # Convert ratings to numeric where possible.
        ratings = pd.to_numeric(
            omdb_df["imdb_rating"],
            errors="coerce"
        ).dropna()

        if not ratings.empty:
            plt.figure(figsize=(8, 5))
            plt.hist(ratings, bins=10)
            plt.title("OMDb IMDb Rating Distribution")
            plt.xlabel("IMDb Rating")
            plt.ylabel("Number of Movies")
            plt.tight_layout()
            plt.savefig(
                figures_dir / "omdb_rating_distribution.png",
                dpi=150,
            )
            plt.close()

        # Genre distribution
        genres = (
            omdb_df["genre"]
            .dropna()
            .astype(str)
            .str.split(",")
            .explode()
            .str.strip()
        )

        genres = genres[genres != ""]

        if not genres.empty:
            top_genres = genres.value_counts().head(10)

            plt.figure(figsize=(9, 5))
            top_genres.sort_values().plot(kind="barh")
            plt.title("Top OMDb Movie Genres")
            plt.xlabel("Number of Movies")
            plt.ylabel("Genre")
            plt.tight_layout()
            plt.savefig(
                figures_dir / "omdb_genre_distribution.png",
                dpi=150,
            )
            plt.close()
