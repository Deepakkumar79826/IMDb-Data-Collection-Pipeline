from pathlib import Path
import os
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

RAW_DATA_PATH = PROJECT_ROOT / os.getenv(
    "RAW_DATA_PATH", "data/raw/IMDB Dataset.csv"
)
CLEANED_DATA_PATH = PROJECT_ROOT / os.getenv(
    "CLEANED_DATA_PATH", "data/processed/imdb_cleaned.csv"
)
SAMPLED_DATA_PATH = PROJECT_ROOT / os.getenv(
    "SAMPLED_DATA_PATH", "data/processed/imdb_stratified_sample.csv"
)
OMDB_OUTPUT_PATH = PROJECT_ROOT / os.getenv(
    "OMDB_OUTPUT_PATH", "data/final/omdb_movies.csv"
)
MOVIE_TITLES_PATH = PROJECT_ROOT / os.getenv(
    "MOVIE_TITLES_PATH", "input/movie_titles.csv"
)

REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

OMDB_CACHE_PATH = PROJECT_ROOT / "data/final/omdb_cache.json"

SAMPLE_SIZE = int(os.getenv("SAMPLE_SIZE", "10000"))
RANDOM_STATE = int(os.getenv("RANDOM_STATE", "42"))

API_DELAY_SECONDS = float(os.getenv("API_DELAY_SECONDS", "1"))
API_MAX_RETRIES = int(os.getenv("API_MAX_RETRIES", "3"))
API_TIMEOUT_SECONDS = int(os.getenv("API_TIMEOUT_SECONDS", "10"))

OMDB_API_KEY = os.getenv("OMDB_API_KEY", "").strip()
OMDB_BASE_URL = "https://www.omdbapi.com/"


def ensure_directories():
    for directory in [
        RAW_DATA_PATH.parent,
        CLEANED_DATA_PATH.parent,
        SAMPLED_DATA_PATH.parent,
        OMDB_OUTPUT_PATH.parent,
        REPORTS_DIR,
        FIGURES_DIR,
        MOVIE_TITLES_PATH.parent,
    ]:
        directory.mkdir(parents=True, exist_ok=True)
