# IMDb Data Collection & Stratified Sampling Pipeline

A Python-based data collection project that combines:

1. The IMDb 50K Movie Reviews dataset from Kaggle.
2. Data cleaning and quality validation.
3. Stratified sampling based on sentiment.
4. Live movie metadata collection through the OMDb API.
5. API error handling, retry logic, rate limiting, and caching.
6. Data-quality and sampling reports.
7. Basic visual analysis.

## Important data-source note

The commonly used IMDb 50K Kaggle CSV contains `review` and `sentiment` columns. It does not reliably provide a movie title for every review. Therefore, this project keeps the two collection streams explicit:

- IMDb reviews -> cleaning -> stratified sample
- Movie title list -> OMDb API -> movie metadata

The project does not falsely claim that each review was directly matched to an OMDb movie.

## Project structure

```text
IMDb-Data-Collection-Pipeline/
├── data/
│   ├── raw/
│   │   └── IMDB Dataset.csv              # Download from Kaggle
│   ├── processed/
│   │   ├── imdb_cleaned.csv
│   │   └── imdb_stratified_sample.csv
│   └── final/
│       └── omdb_movies.csv
├── input/
│   └── movie_titles.csv
├── reports/
│   ├── sampling_report.csv
│   └── data_quality_report.csv
├── notebooks/
│   └── analysis.ipynb
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── load_dataset.py
│   ├── clean_data.py
│   ├── stratified_sampling.py
│   ├── omdb_api.py
│   ├── data_validation.py
│   ├── report_generator.py
│   ├── visualization.py
│   └── pipeline.py
├── .env.example
├── .gitignore
├── main.py
└── requirements.txt
```

## 1. Requirements

- Python 3.10+
- Kaggle IMDb 50K CSV
- OMDb API key

## 2. Installation

Windows PowerShell:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, use:

```powershell
venv\Scripts\activate.bat
```

## 3. Add the Kaggle dataset

Download the IMDb 50K Movie Reviews CSV from Kaggle and place it at:

```text
data/raw/IMDB Dataset.csv
```

The filename can be changed in `.env` if needed.

## 4. Configure OMDb

Copy:

```text
.env.example
```

to:

```text
.env
```

Then add your real API key:

```text
OMDB_API_KEY=your_real_key
```

Never commit `.env`.

## 5. Configure the project

The default configuration is in `.env.example`.

Important values:

```text
SAMPLE_SIZE=10000
RANDOM_STATE=42
API_DELAY_SECONDS=1
API_MAX_RETRIES=3
```

## 6. Run the complete pipeline

```powershell
python main.py
```

The pipeline will:

1. Load the raw IMDb CSV.
2. Validate the required columns.
3. Clean missing, duplicate, and invalid records.
4. Create a stratified sample.
5. Verify the sentiment distribution.
6. Collect movie metadata from OMDb.
7. Retry failed API requests.
8. Cache API results.
9. Validate API data.
10. Generate CSV reports.
11. Generate visualizations.

## 7. Expected outputs

```text
data/processed/imdb_cleaned.csv
data/processed/imdb_stratified_sample.csv
data/final/omdb_movies.csv
reports/sampling_report.csv
reports/data_quality_report.csv
reports/figures/sentiment_distribution.png
reports/figures/sampled_sentiment_distribution.png
reports/figures/omdb_rating_distribution.png
reports/figures/omdb_genre_distribution.png
```

## 8. Run analysis notebook

```powershell
jupyter notebook
```

Open:

```text
notebooks/analysis.ipynb
```

## 9. Key concepts demonstrated

- API data collection
- CSV ingestion
- Data cleaning
- Missing-value handling
- Duplicate removal
- Stratified sampling
- Reproducibility with `random_state`
- API retries
- Rate limiting
- API caching
- Data validation
- Data-quality reporting
- Data visualization
- Modular Python project design

## 10. Why stratified sampling?

The sentiment column is used as the stratum. The sample keeps approximately the same positive/negative distribution as the cleaned source dataset.

Example:

```text
Original:
positive = 50%
negative = 50%

Sample:
positive = 50%
negative = 50%
```

## 11. Security

Do not upload:

```text
.env
```

Do not place the OMDb API key directly in source code.

Use `.env.example` as the public template.

## 12. Limitations

The IMDb 50K review CSV does not provide a clean movie-title field for every review. OMDb data is therefore collected from a separate movie-title input list. A future version could use a source that provides review-to-movie identifiers and then perform an explicit join.


## 13. Streamlit live dashboard

This repository includes `app.py`, a Streamlit dashboard with:

- IMDb CSV upload
- Data cleaning
- Stratified sampling controls
- Original vs sampled distribution
- Downloadable cleaned/sample CSVs
- Live OMDb API collection
- API success/failure metrics
- OMDb result table
- IMDb rating chart
- About/project documentation

### Run locally

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will show a local URL, normally:

```text
http://localhost:8501
```

### Deploy publicly with Streamlit Community Cloud

1. Push the project to a GitHub repository.
2. Sign in to Streamlit Community Cloud.
3. Choose **Create app**.
4. Select your GitHub repository.
5. Select the `main` branch.
6. Set the entrypoint to:

```text
app.py
```

7. Open **Advanced settings**.
8. In **Secrets**, add:

```toml
OMDB_API_KEY = "YOUR_REAL_OMDB_API_KEY"
```

9. Deploy.

After deployment, Streamlit gives the app a public `streamlit.app` URL.

### Important

Do not upload:

```text
.env
.streamlit/secrets.toml
```

Only upload the examples:

```text
.env.example
.streamlit/secrets.toml.example
```

The deployed app lets users upload the IMDb dataset through the browser, so the large raw CSV does not have to be committed to GitHub.
