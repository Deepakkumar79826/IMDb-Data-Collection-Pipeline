import os
from pathlib import Path

import pandas as pd
import streamlit as st

from src.clean_data import clean_imdb_data
from src.data_validation import validate_imdb_data, validate_omdb_data
from src.omdb_api import OMDbClient, collect_movies
from src.stratified_sampling import distribution_table, stratified_sample


st.set_page_config(
    page_title="IMDb Data Collection Pipeline",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Styling
# -----------------------------
st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #666;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="main-title">🎬 IMDb Data Collection & Sampling Pipeline</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">Kaggle IMDb reviews + stratified sampling + live OMDb API collection</div>',
    unsafe_allow_html=True,
)

# -----------------------------
# Helper functions
# -----------------------------
def get_omdb_key():
    """Read OMDb key from Streamlit secrets first, then environment."""
    try:
        if "OMDB_API_KEY" in st.secrets:
            return st.secrets["OMDB_API_KEY"]
    except Exception:
        pass

    return os.getenv("OMDB_API_KEY", "")


def get_titles_from_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return []

    title_df = pd.read_csv(uploaded_file)

    if "title" not in title_df.columns:
        raise ValueError(
            "The movie-title CSV must contain a column named 'title'."
        )

    return (
        title_df["title"]
        .dropna()
        .astype(str)
        .str.strip()
        .loc[lambda x: x != ""]
        .drop_duplicates()
        .tolist()
    )


def download_csv(df, filename):
    return df.to_csv(index=False).encode("utf-8")


# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.header("⚙️ Project Controls")

sample_size = st.sidebar.number_input(
    "Stratified sample size",
    min_value=2,
    max_value=50000,
    value=10000,
    step=100,
)

random_state = st.sidebar.number_input(
    "Random state",
    min_value=0,
    max_value=999999,
    value=42,
)

st.sidebar.divider()

st.sidebar.info(
    "Upload your IMDb CSV in the Sampling tab. "
    "The deployed app does not require the large raw CSV to be stored in GitHub."
)

# -----------------------------
# Tabs
# -----------------------------
tab_dashboard, tab_sampling, tab_omdb, tab_about = st.tabs(
    ["📊 Dashboard", "🎯 Stratified Sampling", "🌐 OMDb API", "ℹ️ About"]
)

# -----------------------------
# Dashboard
# -----------------------------
with tab_dashboard:
    st.subheader("Project Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Data Sources", "2")
    col2.metric("Sampling Method", "Stratified")
    col3.metric("Live API", "OMDb")
    col4.metric("Framework", "Streamlit")

    st.markdown("### 🔄 Pipeline")

    st.code(
        """
Kaggle IMDb CSV
      ↓
Data Validation
      ↓
Data Cleaning
      ↓
Sentiment Distribution
      ↓
Stratified Sampling
      ↓
Sample Validation

Movie Titles
      ↓
OMDb API
      ↓
Retry + Cache
      ↓
API Validation
      ↓
Movie Metadata
        """,
        language="text",
    )

    st.success(
        "The dashboard is designed for Streamlit Community Cloud and "
        "keeps the OMDb API key in Streamlit Secrets."
    )

# -----------------------------
# Sampling
# -----------------------------
with tab_sampling:
    st.subheader("🎯 IMDb Stratified Sampling")

    st.write(
        "Upload the IMDb 50K CSV. The app expects columns named "
        "`review` and `sentiment`."
    )

    imdb_file = st.file_uploader(
        "Upload IMDb Dataset.csv",
        type=["csv"],
        key="imdb_uploader",
    )

    if imdb_file is not None:
        try:
            raw_df = pd.read_csv(imdb_file)

            required = {"review", "sentiment"}
            missing = required - set(raw_df.columns)

            if missing:
                st.error(
                    f"Missing required columns: {sorted(missing)}"
                )
                st.stop()

            st.success(
                f"Loaded {len(raw_df):,} raw records successfully."
            )

            st.markdown("### Raw Dataset Preview")
            st.dataframe(raw_df.head(10), use_container_width=True)

            raw_counts = raw_df["sentiment"].astype(str).str.lower().value_counts()

            c1, c2, c3 = st.columns(3)
            c1.metric("Raw Records", f"{len(raw_df):,}")
            c2.metric("Positive", f"{int(raw_counts.get('positive', 0)):,}")
            c3.metric("Negative", f"{int(raw_counts.get('negative', 0)):,}")

            if st.button(
                "🚀 Clean & Apply Stratified Sampling",
                type="primary",
                key="run_sampling",
            ):
                with st.spinner("Cleaning and sampling..."):
                    cleaned_df, cleaning_metrics = clean_imdb_data(raw_df)

                    actual_sample_size = min(
                        int(sample_size),
                        len(cleaned_df),
                    )

                    sampled_df = stratified_sample(
                        cleaned_df,
                        sample_size=actual_sample_size,
                        random_state=int(random_state),
                        target_column="sentiment",
                    )

                    distribution = distribution_table(
                        cleaned_df,
                        sampled_df,
                    )

                st.session_state["cleaned_df"] = cleaned_df
                st.session_state["sampled_df"] = sampled_df
                st.session_state["distribution"] = distribution

                st.session_state["cleaning_metrics"] = cleaning_metrics
                st.session_state["imdb_metrics"] = validate_imdb_data(
                    cleaned_df
                )

                st.success(
                    f"Completed! Created a {len(sampled_df):,}-record "
                    "stratified sample."
                )

        except Exception as exc:
            st.error(f"Could not process the file: {exc}")

    if "cleaned_df" in st.session_state:
        cleaned_df = st.session_state["cleaned_df"]
        sampled_df = st.session_state["sampled_df"]
        distribution = st.session_state["distribution"]

        st.divider()
        st.subheader("📈 Sampling Results")

        c1, c2, c3 = st.columns(3)
        c1.metric("Clean Records", f"{len(cleaned_df):,}")
        c2.metric("Sample Records", f"{len(sampled_df):,}")
        c3.metric("Sample Retention", f"{len(sampled_df)/len(cleaned_df)*100:.2f}%")

        st.markdown("### Original vs Sample Distribution")
        st.dataframe(distribution, use_container_width=True)

        chart_data = distribution.set_index("class")[
            ["original_percentage", "sample_percentage"]
        ]
        st.bar_chart(chart_data)

        st.markdown("### Sample Preview")
        st.dataframe(sampled_df.head(20), use_container_width=True)

        st.download_button(
            "⬇️ Download Cleaned IMDb Dataset",
            data=download_csv(cleaned_df, "imdb_cleaned.csv"),
            file_name="imdb_cleaned.csv",
            mime="text/csv",
        )

        st.download_button(
            "⬇️ Download Stratified Sample",
            data=download_csv(sampled_df, "imdb_stratified_sample.csv"),
            file_name="imdb_stratified_sample.csv",
            mime="text/csv",
        )

# -----------------------------
# OMDb
# -----------------------------
with tab_omdb:
    st.subheader("🌐 Live OMDb API Collector")

    st.write(
        "Upload a CSV containing a `title` column. The app will query OMDb "
        "and display the collected movie metadata."
    )

    key = get_omdb_key()

    if key:
        st.success("OMDb API key detected securely.")
    else:
        st.warning(
            "OMDb API key is not configured. For Streamlit Cloud, add "
            "`OMDB_API_KEY` under App Settings → Secrets."
        )

    titles_file = st.file_uploader(
        "Upload movie_titles.csv",
        type=["csv"],
        key="titles_uploader",
    )

    if titles_file is not None:
        try:
            titles = get_titles_from_uploaded_file(titles_file)

            st.info(f"Found {len(titles)} unique movie titles.")

            max_titles = st.slider(
                "Number of movies to query",
                min_value=1,
                max_value=max(1, min(len(titles), 100)),
                value=min(len(titles), 20),
            )

            selected_titles = titles[:max_titles]

            st.write("Movies that will be queried:")
            st.write(", ".join(selected_titles))

            if st.button(
                "🌐 Fetch Live OMDb Data",
                type="primary",
                key="run_omdb",
            ):
                if not key:
                    st.error(
                        "Add your OMDb API key in Streamlit Secrets first."
                    )
                else:
                    with st.spinner(
                        "Calling OMDb API. This may take a little while "
                        "because requests are rate-limited..."
                    ):
                        cache_path = Path("/tmp/omdb_cache.json")

                        client = OMDbClient(
                            api_key=key,
                            base_url="https://www.omdbapi.com/",
                            cache_path=cache_path,
                            delay_seconds=1.0,
                            max_retries=3,
                            timeout_seconds=10,
                        )

                        omdb_df, collection_metrics = collect_movies(
                            client,
                            selected_titles,
                        )

                    st.session_state["omdb_df"] = omdb_df
                    st.session_state["omdb_collection_metrics"] = (
                        collection_metrics
                    )

                    st.success("OMDb collection finished.")

        except Exception as exc:
            st.error(f"Could not process movie titles: {exc}")

    if "omdb_df" in st.session_state:
        omdb_df = st.session_state["omdb_df"]
        collection_metrics = st.session_state[
            "omdb_collection_metrics"
        ]

        st.divider()

        c1, c2, c3 = st.columns(3)
        c1.metric(
            "Requested",
            collection_metrics["requested_movies"],
        )
        c2.metric(
            "Successful",
            collection_metrics["successful_movies"],
        )
        c3.metric(
            "Failed",
            collection_metrics["failed_movies"],
        )

        if not omdb_df.empty:
            st.markdown("### Movie Metadata")
            st.dataframe(omdb_df, use_container_width=True)

            st.markdown("### IMDb Ratings")
            ratings = pd.to_numeric(
                omdb_df["imdb_rating"],
                errors="coerce",
            ).dropna()

            if not ratings.empty:
                st.bar_chart(
                    ratings.value_counts().sort_index()
                )

            st.download_button(
                "⬇️ Download OMDb Dataset",
                data=download_csv(omdb_df, "omdb_movies.csv"),
                file_name="omdb_movies.csv",
                mime="text/csv",
            )

            st.markdown("### API Data Quality")
            st.json(validate_omdb_data(omdb_df))
        else:
            st.warning("No successful OMDb records were returned.")

# -----------------------------
# About
# -----------------------------
with tab_about:
    st.subheader("ℹ️ About This Project")

    st.markdown(
        """
### Objective

Build a practical data collection pipeline that demonstrates:

- Static dataset ingestion
- Data cleaning
- Data validation
- Stratified sampling
- Live API data collection
- API error handling
- Retry logic
- Rate limiting
- Data-quality reporting
- Data visualization

### Why two data streams?

The commonly used IMDb 50K Kaggle review CSV contains review text and
sentiment labels, but it does not reliably provide a movie title for every
review. Therefore, the project keeps review sampling and OMDb movie metadata
collection as separate, clearly documented streams.

### Technologies

- Python
- Pandas
- Scikit-learn
- Requests
- OMDb API
- Streamlit
- Matplotlib
- Seaborn
- GitHub
- Streamlit Community Cloud
        """
    )

    st.info(
        "For deployment, store the OMDb key in Streamlit Community Cloud "
        "Secrets rather than committing it to GitHub."
    )
