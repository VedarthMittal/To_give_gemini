import logging
import time
import pandas as pd
import requests
from pathlib import Path

LOGGER = logging.getLogger(__name__)

COUNTRIES_ISO3 = [
    "AUT","BEL","CYP","DEU","ESP","EST","FIN","FRA",
    "GRC","IRL","ITA","LTU","LUX","LVA","MLT","NLD","PRT","SVK","SVN"
]

def download_worldbank(indicator: str, filename: str, label: str):
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    country_str = ";".join(COUNTRIES_ISO3)
    url = f"https://api.worldbank.org/v2/country/{country_str}/indicator/{indicator}"
    params = {"format": "json", "date": "2003:2024", "per_page": 1000}

    data = None
    for attempt in range(1, 4):
        try:
            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()
            break
        except requests.RequestException as e:
            if attempt == 3:
                raise
            LOGGER.warning(f"Retry {attempt}/3 after request error: {e}")
            time.sleep(2 * attempt)

    records = data[1] if isinstance(data, list) and len(data) > 1 and data[1] is not None else []
    rows = []
    for r in records:
        if r.get("value") is not None:
            rows.append({
                "countryiso3code": r["countryiso3code"],
                "date": int(r["date"]),
                "value": float(r["value"])
            })

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(["countryiso3code", "date"]).reset_index(drop=True)
    
    output_path = raw_dir / filename
    df.to_csv(output_path, index=False)
    LOGGER.info(f"{label} - saved {len(df)} rows to {output_path}")

def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    download_worldbank("FB.AST.NPER.ZS", "worldbank_npl_ratio.csv", "NPL Ratio")
    download_worldbank("FB.BNK.CAPA.ZS", "worldbank_capital_ratio.csv", "Bank Capital Ratio")

if __name__ == "__main__":
    main()
