import logging
import pandas as pd
import eurostat
from pathlib import Path

LOGGER = logging.getLogger(__name__)

COUNTRIES_ISO2 = [
    "AT", "BE", "CY", "DE", "EE", "ES", "FI", "FR", "GR", "IE", 
    "IT", "LT", "LU", "LV", "MT", "NL", "PT", "SI", "SK"
]

def download_eurostat_gdp() -> pd.DataFrame:
    """
    Downloads Quarterly Nominal GDP (Current Prices, Million EUR) 
    AND YoY Real GDP Growth (Chain-linked volumes, percentage change compared to same quarter in previous year).
    Dataset: namq_10_gdp
    """
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    # Eurostat uses 'EL' for Greece
    geo_codes = ["EL" if c == "GR" else c for c in COUNTRIES_ISO2]
    
    LOGGER.info("Fetching Quarterly GDP Data from Eurostat...")
    df_raw = eurostat.get_data_df(
        "namq_10_gdp",
        flags=False,
        filter_pars={
            "na_item": "B1GQ",    # Gross domestic product at market prices
            "s_adj": "SCA",       # Seasonally and calendar adjusted data
            "unit": ["CP_MEUR", "CLV_PCH_SM"], # Nominal and YoY Growth
            "geo": geo_codes,
        }
    )
    
    if df_raw is None or df_raw.empty:
        raise ValueError("No data returned from Eurostat.")

    # Melt the dataframe
    id_vars = [c for c in df_raw.columns if not c.startswith("20") and not c.startswith("19")]
    time_vars = [c for c in df_raw.columns if c.startswith("20") or c.startswith("19")]
    
    df_melted = df_raw.melt(id_vars=id_vars, value_vars=time_vars,
                            var_name="date", value_name="value")
    
    # Find country column (usually 'geo\TIME_PERIOD' or 'geo')
    country_col = [c for c in id_vars if "geo" in c.lower()][0]
    
    df_clean = df_melted[[country_col, "unit", "date", "value"]].copy()
    df_clean = df_clean.rename(columns={country_col: "country"})
    
    # Replace EL with GR
    df_clean["country"] = df_clean["country"].replace({"EL": "GR"})
    df_clean = df_clean.dropna(subset=["value"])
    df_clean = df_clean[df_clean["date"].str.startswith("20")]
    
    # Pivot to get Nominal and Growth as columns
    df_pivoted = df_clean.pivot_table(index=['country', 'date'], columns='unit', values='value').reset_index()
    df_pivoted = df_pivoted.rename(columns={
        'CP_MEUR': 'nominal_gdp_millions',
        'CLV_PCH_SM': 'gdp_growth'
    })
    
    df_pivoted = df_pivoted.sort_values(["country", "date"]).reset_index(drop=True)
    
    output_path = raw_dir / "eurostat_quarterly_gdp.csv"
    df_pivoted.to_csv(output_path, index=False)
    
    LOGGER.info(f"Saved Quarterly GDP to {output_path} ({len(df_pivoted)} rows)")
    print(f"Saved {len(df_pivoted)} rows to {output_path.name}")
    return df_pivoted

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    download_eurostat_gdp()
