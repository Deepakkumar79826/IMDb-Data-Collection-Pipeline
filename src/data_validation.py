import pandas as pd


def validate_imdb_data(df: pd.DataFrame) -> dict:
    """Create validation metrics for IMDb review data."""
    sentiment_counts = df["sentiment"].value_counts()

    return {
        "dataset_type": "IMDb reviews",
        "records": len(df),
        "columns": len(df.columns),
        "missing_reviews": int(df["review"].isna().sum()),
        "missing_sentiment": int(df["sentiment"].isna().sum()),
        "duplicate_reviews": int(df.duplicated(subset=["review"]).sum()),
        "positive_records": int(sentiment_counts.get("positive", 0)),
        "negative_records": int(sentiment_counts.get("negative", 0)),
    }


def validate_omdb_data(df: pd.DataFrame) -> dict:
    """Create validation metrics for OMDb movie data."""
    if df.empty:
        return {
            "dataset_type": "OMDb movies",
            "records": 0,
            "duplicate_imdb_ids": 0,
            "missing_titles": 0,
            "missing_imdb_ids": 0,
            "missing_ratings": 0,
        }

    return {
        "dataset_type": "OMDb movies",
        "records": len(df),
        "duplicate_imdb_ids": int(
            df["imdb_id"].dropna().duplicated().sum()
        ),
        "missing_titles": int(df["title"].isna().sum()),
        "missing_imdb_ids": int(df["imdb_id"].isna().sum()),
        "missing_ratings": int(df["imdb_rating"].isna().sum()),
    }
