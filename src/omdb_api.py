import json
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests


class OMDbClient:
    """Small OMDb client with caching, retries, timeout, and rate limiting."""

    def __init__(
        self,
        api_key: str,
        base_url: str,
        cache_path: Path,
        delay_seconds: float = 1.0,
        max_retries: int = 3,
        timeout_seconds: int = 10,
    ):
        if not api_key or api_key == "your_omdb_api_key_here":
            raise ValueError(
                "OMDB_API_KEY is missing. Put your real OMDb API key in .env."
            )

        self.api_key = api_key
        self.base_url = base_url
        self.cache_path = cache_path
        self.delay_seconds = max(0.0, delay_seconds)
        self.max_retries = max(1, max_retries)
        self.timeout_seconds = timeout_seconds
        self.cache = self._load_cache()

    def _load_cache(self) -> dict[str, Any]:
        if not self.cache_path.exists():
            return {}

        try:
            with self.cache_path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return {}

    def _save_cache(self):
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        with self.cache_path.open("w", encoding="utf-8") as file:
            json.dump(self.cache, file, indent=2, ensure_ascii=False)

    def get_movie(self, title: str) -> dict[str, Any]:
        """Fetch one movie by title, using cache when available."""
        normalized_title = " ".join(str(title).strip().split())

        if not normalized_title:
            return {
                "Response": "False",
                "Error": "Empty movie title",
            }

        cache_key = normalized_title.lower()

        if cache_key in self.cache:
            return self.cache[cache_key]

        params = {
            "apikey": self.api_key,
            "t": normalized_title,
            "r": "json",
        }

        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(
                    self.base_url,
                    params=params,
                    timeout=self.timeout_seconds,
                )
                response.raise_for_status()
                data = response.json()

                self.cache[cache_key] = data
                self._save_cache()

                if self.delay_seconds:
                    time.sleep(self.delay_seconds)

                return data

            except (requests.RequestException, ValueError) as exc:
                last_error = str(exc)

                if attempt < self.max_retries:
                    wait_seconds = attempt * 2
                    print(
                        f"  Retry {attempt}/{self.max_retries - 1} "
                        f"after error: {exc}"
                    )
                    time.sleep(wait_seconds)

        return {
            "Response": "False",
            "Error": f"Request failed after retries: {last_error}",
        }


def read_movie_titles(path: Path) -> list[str]:
    """Read a CSV containing a title column."""
    if not path.exists():
        raise FileNotFoundError(f"Movie title file not found: {path}")

    df = pd.read_csv(path)

    if "title" not in df.columns:
        raise ValueError(
            f"Movie title file must contain a 'title' column. "
            f"Found: {list(df.columns)}"
        )

    titles = (
        df["title"]
        .dropna()
        .astype(str)
        .str.strip()
        .loc[lambda series: series != ""]
        .drop_duplicates()
        .tolist()
    )

    return titles


def collect_movies(client: OMDbClient, titles: list[str]) -> tuple[pd.DataFrame, dict]:
    """Collect selected metadata from OMDb."""
    records = []
    failed = []

    for index, title in enumerate(titles, start=1):
        print(f"[OMDb {index}/{len(titles)}] {title}")

        data = client.get_movie(title)

        if data.get("Response") == "True":
            records.append(
                {
                    "query_title": title,
                    "title": data.get("Title"),
                    "year": data.get("Year"),
                    "rated": data.get("Rated"),
                    "released": data.get("Released"),
                    "runtime": data.get("Runtime"),
                    "genre": data.get("Genre"),
                    "director": data.get("Director"),
                    "writer": data.get("Writer"),
                    "actors": data.get("Actors"),
                    "plot": data.get("Plot"),
                    "language": data.get("Language"),
                    "country": data.get("Country"),
                    "awards": data.get("Awards"),
                    "imdb_rating": data.get("imdbRating"),
                    "imdb_votes": data.get("imdbVotes"),
                    "imdb_id": data.get("imdbID"),
                }
            )
        else:
            failed.append(
                {
                    "query_title": title,
                    "error": data.get("Error", "Unknown error"),
                }
            )

    result = pd.DataFrame(records)

    metrics = {
        "requested_movies": len(titles),
        "successful_movies": len(records),
        "failed_movies": len(failed),
        "failed_titles": "; ".join(
            f"{item['query_title']}: {item['error']}" for item in failed
        ),
    }

    return result, metrics
