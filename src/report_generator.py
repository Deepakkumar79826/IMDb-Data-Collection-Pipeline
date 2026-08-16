from pathlib import Path
import pandas as pd


def save_sampling_report(
    distribution_df: pd.DataFrame,
    output_path: Path,
):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    distribution_df.to_csv(output_path, index=False)


def save_quality_report(
    imdb_metrics: dict,
    omdb_metrics: dict,
    output_path: Path,
):
    rows = []

    for metric, value in imdb_metrics.items():
        rows.append(
            {
                "dataset": "IMDb",
                "metric": metric,
                "value": value,
            }
        )

    for metric, value in omdb_metrics.items():
        rows.append(
            {
                "dataset": "OMDb",
                "metric": metric,
                "value": value,
            }
        )

    report_df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    report_df.to_csv(output_path, index=False)

    return report_df
