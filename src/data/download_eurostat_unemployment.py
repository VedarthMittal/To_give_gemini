import logging
import pandas as pd
import eurostat
from pathlib import Path

LOGGER = logging.getLogger(__name__)

ISO3_TO_ISO2 = {
    "AUT":"AT","BEL":"BE","CYP":"CY","DEU":"DE","ESP":"ES","EST":"EE",
    "FIN":"FI","FRA":"FR","GRC":"GR","IRL":"IE","ITA":"IT","LTU":"LT",
    "LUX":"LU","LVA":"LV","MLT":"MT","NLD":"NL","PRT":"PT","SVK":"SK","SVN":"SI"
}

def download_unemployment():
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    countries_iso2 = ["EL" if c == "GR" else c for c in ISO3_TO_ISO2.values()]
    
    LOGGER.info("Fetching unemployment data from Eurostat...")
    df_raw = eurostat.get_data_df(
        "une_rt_m",
        flags=False,
        filter_pars={
            "sex": "T",
            "age": "TOTAL",
            "unit": "PC_ACT",
            "s_adj": "SA",
            "geo": countries_iso2,
        }
    )
    
    id_vars = [c for c in df_raw.columns if not c.startswith("20") and not c.startswith("19")]
    time_vars = [c for c in df_raw.columns if c.startswith("20") or c.startswith("19")]
    
    df_unemp = df_raw.melt(id_vars=id_vars, value_vars=time_vars, var_name="date", value_name="unemployment")
    
    country_col = [c for c in id_vars if "geo" in c.lower()][0]
    df_unemp = df_unemp[[country_col, "date", "unemployment"]].copy()
    df_unemp = df_unemp.rename(columns={country_col: "country"})
    
    df_unemp["country"] = df_unemp["country"].replace({"EL": "GR"})
    df_unemp["date"] = df_unemp["date"].str.replace("M", "-", regex=False)
    
    df_unemp = df_unemp.dropna(subset=["unemployment"])
    df_unemp["unemployment"] = pd.to_numeric(df_unemp["unemployment"], errors="coerce")
    df_unemp = df_unemp.dropna(subset=["unemployment"])
    
    df_unemp = df_unemp[(df_unemp["date"] >= "2003-01") & (df_unemp["date"] <= "2025-12")].copy()
    df_unemp = df_unemp.sort_values(["country", "date"]).reset_index(drop=True)
    
    output_path = raw_dir / "unemployment_monthly.csv"
    df_unemp.to_csv(output_path, index=False)
    LOGGER.info(f"Unemployment - saved {len(df_unemp)} rows to {output_path}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    download_unemployment()
