import pandas as pd
from sklearn.model_selection import train_test_split


def stratified_sample(
    df: pd.DataFrame,
    sample_size: int,
    random_state: int = 42,
    target_column: str = "sentiment",
) -> pd.DataFrame:
    """Select a representative sample while preserving target proportions."""
    if sample_size <= 0:
        raise ValueError("sample_size must be greater than 0.")

    if sample_size > len(df):
        raise ValueError(
            f"sample_size ({sample_size}) cannot exceed dataset size ({len(df)})."
        )

    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' not found.")

    sampled, _ = train_test_split(
        df,
        train_size=sample_size,
        stratify=df[target_column],
        random_state=random_state,
    )

    return sampled.reset_index(drop=True)


def distribution_table(
    original: pd.DataFrame,
    sampled: pd.DataFrame,
    column: str = "sentiment",
) -> pd.DataFrame:
    """Compare original and sampled class distributions."""
    original_counts = original[column].value_counts()
    sampled_counts = sampled[column].value_counts()

    labels = sorted(set(original_counts.index) | set(sampled_counts.index))

    rows = []
    for label in labels:
        original_count = int(original_counts.get(label, 0))
        sampled_count = int(sampled_counts.get(label, 0))

        rows.append(
            {
                "class": label,
                "original_count": original_count,
                "original_percentage": round(
                    original_count / len(original) * 100, 4
                ),
                "sample_count": sampled_count,
                "sample_percentage": round(
                    sampled_count / len(sampled) * 100, 4
                ),
            }
        )

    return pd.DataFrame(rows)
