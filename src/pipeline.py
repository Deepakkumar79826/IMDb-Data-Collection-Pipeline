import pandas as pd

from .clean_data import clean_imdb_data
from .config import (
    API_DELAY_SECONDS,
    API_MAX_RETRIES,
    API_TIMEOUT_SECONDS,
    CLEANED_DATA_PATH,
    FIGURES_DIR,
    MOVIE_TITLES_PATH,
    OMDB_API_KEY,
    OMDB_BASE_URL,
    OMDB_CACHE_PATH,
    OMDB_OUTPUT_PATH,
    RANDOM_STATE,
    REPORTS_DIR,
    RAW_DATA_PATH,
    SAMPLE_SIZE,
    SAMPLED_DATA_PATH,
)
from .data_validation import validate_imdb_data, validate_omdb_data
from .load_dataset import load_imdb_data
from .omdb_api import OMDbClient, collect_movies, read_movie_titles
from .report_generator import save_quality_report, save_sampling_report
from .stratified_sampling import distribution_table, stratified_sample
from .visualization import create_visualizations


def run_pipeline():
    print("=" * 70)
    print("IMDb DATA COLLECTION & STRATIFIED SAMPLING PIPELINE")
    print("=" * 70)

    # ---------------------------------------------------------------
    # 1. Load
    # ---------------------------------------------------------------
    print("\n[1/10] Loading IMDb dataset...")
    raw_df = load_imdb_data(RAW_DATA_PATH)
    print(f"Loaded {len(raw_df):,} raw records.")

    # ---------------------------------------------------------------
    # 2. Clean
    # ---------------------------------------------------------------
    print("\n[2/10] Cleaning IMDb dataset...")
    cleaned_df, cleaning_metrics = clean_imdb_data(raw_df)
    cleaned_df.to_csv(CLEANED_DATA_PATH, index=False)
    print(f"Cleaned records: {len(cleaned_df):,}")

    # ---------------------------------------------------------------
    # 3. Validate cleaned IMDb data
    # ---------------------------------------------------------------
    print("\n[3/10] Validating cleaned IMDb data...")
    imdb_metrics = validate_imdb_data(cleaned_df)
    print(imdb_metrics)

    # ---------------------------------------------------------------
    # 4. Stratified sample
    # ---------------------------------------------------------------
    print("\n[4/10] Applying stratified sampling...")
    actual_sample_size = min(SAMPLE_SIZE, len(cleaned_df))
    sampled_df = stratified_sample(
        cleaned_df,
        sample_size=actual_sample_size,
        random_state=RANDOM_STATE,
        target_column="sentiment",
    )
    sampled_df.to_csv(SAMPLED_DATA_PATH, index=False)

    distribution_df = distribution_table(cleaned_df, sampled_df)
    save_sampling_report(
        distribution_df,
        REPORTS_DIR / "sampling_report.csv",
    )

    print("\nSampling distribution:")
    print(distribution_df.to_string(index=False))

    # ---------------------------------------------------------------
    # 5. OMDb setup
    # ---------------------------------------------------------------
    print("\n[5/10] Preparing OMDb API collector...")
    if not OMDB_API_KEY:
        raise ValueError(
            "OMDB_API_KEY is missing. Create .env from .env.example "
            "and add your real API key."
        )

    titles = read_movie_titles(MOVIE_TITLES_PATH)
    print(f"Movie titles to collect: {len(titles)}")

    client = OMDbClient(
        api_key=OMDB_API_KEY,
        base_url=OMDB_BASE_URL,
        cache_path=OMDB_CACHE_PATH,
        delay_seconds=API_DELAY_SECONDS,
        max_retries=API_MAX_RETRIES,
        timeout_seconds=API_TIMEOUT_SECONDS,
    )

    # ---------------------------------------------------------------
    # 6. OMDb collection
    # ---------------------------------------------------------------
    print("\n[6/10] Collecting live movie metadata from OMDb...")
    omdb_df, omdb_collection_metrics = collect_movies(client, titles)

    if not omdb_df.empty:
        omdb_df.to_csv(OMDB_OUTPUT_PATH, index=False)
    else:
        # Keep output schema even if all API requests fail.
        pd.DataFrame(
            columns=[
                "query_title", "title", "year", "rated", "released",
                "runtime", "genre", "director", "writer", "actors",
                "plot", "language", "country", "awards",
                "imdb_rating", "imdb_votes", "imdb_id",
            ]
        ).to_csv(OMDB_OUTPUT_PATH, index=False)

    print(
        f"Successful OMDb records: "
        f"{omdb_collection_metrics['successful_movies']}"
    )
    print(
        f"Failed OMDb records: "
        f"{omdb_collection_metrics['failed_movies']}"
    )

    # ---------------------------------------------------------------
    # 7. Validate OMDb data
    # ---------------------------------------------------------------
    print("\n[7/10] Validating OMDb data...")
    omdb_metrics = validate_omdb_data(omdb_df)
    print(omdb_metrics)

    # ---------------------------------------------------------------
    # 8. Reports
    # ---------------------------------------------------------------
    print("\n[8/10] Generating data-quality report...")
    combined_imdb_metrics = {
        **cleaning_metrics,
        **imdb_metrics,
    }
    combined_omdb_metrics = {
        **omdb_collection_metrics,
        **omdb_metrics,
    }

    save_quality_report(
        combined_imdb_metrics,
        combined_omdb_metrics,
        REPORTS_DIR / "data_quality_report.csv",
    )

    # ---------------------------------------------------------------
    # 9. Visualizations
    # ---------------------------------------------------------------
    print("\n[9/10] Creating visualizations...")
    create_visualizations(
        cleaned_df,
        sampled_df,
        omdb_df,
        FIGURES_DIR,
    )

    # ---------------------------------------------------------------
    # 10. Final summary
    # ---------------------------------------------------------------
    print("\n[10/10] Pipeline completed successfully.")
    print("\nOutput files:")
    print(f"  Cleaned IMDb: {CLEANED_DATA_PATH}")
    print(f"  Stratified sample: {SAMPLED_DATA_PATH}")
    print(f"  OMDb data: {OMDB_OUTPUT_PATH}")
    print(f"  Sampling report: {REPORTS_DIR / 'sampling_report.csv'}")
    print(
        f"  Quality report: "
        f"{REPORTS_DIR / 'data_quality_report.csv'}"
    )
    print(f"  Figures: {FIGURES_DIR}")

    return {
        "raw_records": len(raw_df),
        "clean_records": len(cleaned_df),
        "sample_records": len(sampled_df),
        "omdb_successful": omdb_collection_metrics["successful_movies"],
        "omdb_failed": omdb_collection_metrics["failed_movies"],
    }
