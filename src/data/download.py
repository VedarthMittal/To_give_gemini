from __future__ import annotations

import io
import logging
import time
from pathlib import Path

import pandas as pd
import requests

BASE_URL = "https://data-api.ecb.europa.eu/service/data/"
REQUEST_PARAMS = {
    "format": "csvdata",
    "startPeriod": "2003-01",
    "endPeriod": "2025-12",
}
REQUEST_HEADERS = {"Accept": "text/csv"}

COUNTRIES = [
    "AT",
    "BE",
    "CY",
    "DE",
    "EE",
    "ES",
    "FI",
    "FR",
    "GR",
    "IE",
    "IT",
    "LT",
    "LU",
    "LV",
    "MT",
    "NL",
    "PT",
    "SI",
    "SK",
]

LOGGER = logging.getLogger(__name__)


def fetch_ecb_series(dataflow: str, key: str, save_name: str) -> pd.DataFrame:
    """Fetches a series from ECB SDW, saves raw CSV to data/raw/, returns DataFrame."""
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    url = f"{BASE_URL}{dataflow}/{key}"
    LOGGER.info("Fetching ECB series: dataflow=%s save_name=%s", dataflow, save_name)

    try:
        response = requests.get(
            url,
            params=REQUEST_PARAMS,
            headers=REQUEST_HEADERS,
            timeout=60,
        )
        response.raise_for_status()

        raw_path = raw_dir / f"{save_name}.csv"
        raw_path.write_text(response.text, encoding="utf-8")

        df = pd.read_csv(io.StringIO(response.text))
        LOGGER.info(
            "Saved raw CSV to %s (%d rows, %d columns)",
            raw_path,
            df.shape[0],
            df.shape[1],
        )
        return df
    finally:
        # Be polite to the API regardless of success or failure.
        time.sleep(1)


def combine_policy_rates() -> pd.DataFrame:
    """Combines MRR_MBR and MRR_FR policy rates into one monthly series."""
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"

    mbrr_path = raw_dir / "ecb_policy_rate_mbrr.csv"
    mrr_fr_path = raw_dir / "ecb_policy_rate.csv"
    output_path = raw_dir / "ecb_policy_rate_combined.csv"

    df_mbrr = pd.read_csv(mbrr_path, usecols=["TIME_PERIOD", "OBS_VALUE"])
    df_mrr_fr = pd.read_csv(mrr_fr_path, usecols=["TIME_PERIOD", "OBS_VALUE"])
    manual_row = pd.DataFrame(
        [{"TIME_PERIOD": "2002-12-05", "OBS_VALUE": 2.75}]
    )

    # Prioritize MRR_FR values when both files contain the same month.
    combined = pd.concat(
        [
            df_mrr_fr.assign(_priority=0),
            df_mbrr.assign(_priority=1),
            manual_row.assign(_priority=2),
        ],
        ignore_index=True,
    )
    combined = combined.sort_values(["TIME_PERIOD", "_priority"], kind="mergesort")
    combined = combined.dropna(subset=["OBS_VALUE"])
    combined = combined.drop_duplicates(subset=["TIME_PERIOD"], keep="first")
    combined = combined.sort_values("TIME_PERIOD").drop(columns=["_priority"])

    combined.to_csv(output_path, index=False)

    if combined.empty:
        print("- ecb_policy_rate_combined: 0 rows (no date range available)")
    else:
        date_min = combined["TIME_PERIOD"].min()
        date_max = combined["TIME_PERIOD"].max()
        print("- ecb_policy_rate_combined first 5 rows:")
        print(combined.head(5).to_string(index=False))
        print("- ecb_policy_rate_combined last 3 rows:")
        print(combined.tail(3).to_string(index=False))
        print(f"- ecb_policy_rate_combined row count: {combined.shape[0]}")
        print(f"- ecb_policy_rate_combined date range: {date_min} to {date_max}")

    return combined


def fetch_with_404_fallback(
    primary_dataflow: str,
    primary_key: str,
    save_name: str,
    fallback_dataflow: str,
    fallback_key: str,
) -> tuple[pd.DataFrame, str]:
    """Fetches a series and retries with fallback dataflow/key only on HTTP 404."""
    try:
        return fetch_ecb_series(primary_dataflow, primary_key, save_name), "primary"
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else None
        if status_code == 404:
            LOGGER.warning(
                "Primary endpoint returned 404 for %s. Retrying with fallback.",
                save_name,
            )
            return (
                fetch_ecb_series(fallback_dataflow, fallback_key, save_name),
                "fallback",
            )
        raise


def print_rows_date_countries(df: pd.DataFrame, save_name: str) -> None:
    """Prints rows, date range, and countries for cross-country monthly datasets."""
    rows = df.shape[0]
    print(f"- {save_name} rows: {rows}")

    if "TIME_PERIOD" in df.columns and not df.empty:
        date_min = df["TIME_PERIOD"].min()
        date_max = df["TIME_PERIOD"].max()
        print(f"- date range: {date_min} to {date_max}")
    else:
        print("- date range: not available")

    if "REF_AREA" in df.columns:
        countries = sorted(df["REF_AREA"].dropna().astype(str).unique().tolist())
        print(f"- countries found ({len(countries)}): {', '.join(countries)}")
    else:
        print("- countries found: not available")


def main() -> None:
    succeeded: list[str] = []
    failed: list[tuple[str, str]] = []

    print("\nSSI HHI - Banking concentration")
    ssi_hhi_key = (
        "A.AT+BE+CY+DE+EE+ES+FI+FR+GR+IE+IT+LT+LU+LV+MT+NL+PT+SI+SK."
        "122C.H20.X.U6.Z0Z.Z"
    )
    try:
        ssi_hhi_df = fetch_ecb_series(
            dataflow="SSI",
            key=ssi_hhi_key,
            save_name="ssi_hhi",
        )
        print_rows_date_countries(ssi_hhi_df, "ssi_hhi")
        succeeded.append("SSI HHI")
    except requests.RequestException as exc:
        failed.append(("SSI HHI", str(exc)))
        LOGGER.error("Request failed for SSI HHI: %s", exc)
    except pd.errors.ParserError as exc:
        failed.append(("SSI HHI", str(exc)))
        LOGGER.error("CSV parsing failed for SSI HHI: %s", exc)
    except Exception as exc:  # noqa: BLE001
        failed.append(("SSI HHI", str(exc)))
        LOGGER.exception("Unexpected error for SSI HHI: %s", exc)

    print("\nFinal summary")
    if succeeded:
        print("Succeeded:")
        for item in succeeded:
            print(f"- {item}")
    else:
        print("Succeeded:")
        print("- None")

    if failed:
        print("Failed:")
        for item, reason in failed:
            print(f"- {item}: {reason}")
    else:
        print("Failed:")
        print("- None")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    main()
