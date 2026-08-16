from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = {"review", "sentiment"}


def load_imdb_data(path: Path) -> pd.DataFrame:
    """Load the raw IMDb CSV and validate required columns."""
    if not path.exists():
        raise FileNotFoundError(
            f"IMDb dataset not found at: {path}\n"
            "Download the Kaggle IMDb 50K CSV and place it at this path."
        )

    df = pd.read_csv(path)

    missing_columns = REQUIRED_COLUMNS - set(df.columns)
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}. "
            f"Found columns: {list(df.columns)}"
        )

    return df
