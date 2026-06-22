import io
import logging
from pathlib import Path
import pandas as pd
import requests

LOGGER = logging.getLogger(__name__)

BASE_URL = "https://data-api.ecb.europa.eu/service/data/"
REQUEST_HEADERS = {"Accept": "text/csv"}

def download_euribor() -> pd.DataFrame:
    """
    Downloads 3-month Euribor (Monthly) from ECB SDW.
    Dataflow: FM (Financial Market Data)
    Key: M.U2.EUR.RT.MM.EURIBOR3MD_.HSTA
    """
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    dataflow = "FM"
    key = "M.U2.EUR.RT.MM.EURIBOR3MD_.HSTA"
    url = f"{BASE_URL}{dataflow}/{key}"
    
    LOGGER.info(f"Fetching 3-Month Euribor from ECB: {key}")
    
    response = requests.get(
        url,
        params={"format": "csvdata", "startPeriod": "2002-01", "endPeriod": "2025-12"},
        headers=REQUEST_HEADERS,
        timeout=60,
    )
    response.raise_for_status()
    
    df = pd.read_csv(io.StringIO(response.text))
    output_path = raw_dir / "ecb_euribor_3m.csv"
    df.to_csv(output_path, index=False)
    
    LOGGER.info(f"Saved Euribor to {output_path} ({len(df)} rows)")
    print(f"Saved {len(df)} rows to {output_path.name}")
    if not df.empty:
         print(f"Date range: {df['TIME_PERIOD'].min()} to {df['TIME_PERIOD'].max()}")
    return df

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    download_euribor()
