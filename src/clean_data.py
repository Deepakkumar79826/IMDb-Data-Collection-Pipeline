import pandas as pd


def clean_imdb_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean IMDb reviews and return the cleaned frame plus quality metrics."""
    original_rows = len(df)

    df = df.copy()

    missing_before = int(df[["review", "sentiment"]].isna().any(axis=1).sum())

    df["review"] = df["review"].astype("string").str.strip()
    df["sentiment"] = df["sentiment"].astype("string").str.strip().str.lower()

    empty_review_mask = df["review"].isna() | (df["review"].str.len() == 0)
    df = df.loc[~empty_review_mask].copy()

    df = df.dropna(subset=["sentiment"])
    invalid_sentiment_mask = ~df["sentiment"].isin(["positive", "negative"])
    invalid_sentiments = int(invalid_sentiment_mask.sum())
    df = df.loc[~invalid_sentiment_mask].copy()

    duplicate_count = int(df.duplicated(subset=["review"]).sum())
    df = df.drop_duplicates(subset=["review"]).reset_index(drop=True)

    metrics = {
        "raw_records": original_rows,
        "missing_rows_before_cleaning": missing_before,
        "invalid_sentiment_rows_removed": invalid_sentiments,
        "duplicate_reviews_removed": duplicate_count,
        "clean_records": len(df),
        "clean_positive": int((df["sentiment"] == "positive").sum()),
        "clean_negative": int((df["sentiment"] == "negative").sum()),
    }

    return df, metrics
