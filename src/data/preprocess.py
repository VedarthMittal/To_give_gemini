import pandas as pd
import numpy as np
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
LOGGER = logging.getLogger(__name__)

def preprocess_panel():
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    # 1. Create Master Date-Country Spine (Jan 2003 - Dec 2025)
    countries = ["AT", "BE", "CY", "DE", "EE", "ES", "FI", "FR", "GR", "IE", 
                 "IT", "LT", "LU", "LV", "MT", "NL", "PT", "SI", "SK"]
    dates = pd.date_range(start="2003-01-01", end="2025-12-01", freq="MS").strftime("%Y-%m")
    spine = pd.MultiIndex.from_product([countries, dates], names=["country", "date"]).to_frame(index=False)

    # 2. Helper to load and align ECB/Monthly data
    def load_monthly(file_name, val_name):
        df = pd.read_csv(raw_dir / file_name)
        c_col = 'REF_AREA' if 'REF_AREA' in df.columns else 'country'
        t_col = 'TIME_PERIOD' if 'TIME_PERIOD' in df.columns else 'date'
        v_col = 'OBS_VALUE' if 'OBS_VALUE' in df.columns else val_name
        df = df[[c_col, t_col, v_col]].copy()
        df.columns = ["country", "date", val_name]
        return df

    # 3. Load Monthly Series
    nfc_rates = load_monthly("mir_nfc_lending_rates.csv", "lending_rate_nfc")
    hh_rates = load_monthly("mir_household_lending_rates.csv", "lending_rate_hh")
    hicp = load_monthly("hicp_inflation.csv", "hicp_index")
    unemp = load_monthly("unemployment_monthly.csv", "unemployment")
    sov_yields = load_monthly("sovereign_bond_yields.csv", "sov_yield")
    loans = load_monthly("bsi_nfc_loans.csv", "loan_stock")
    euribor = pd.read_csv(raw_dir / "ecb_euribor_3m.csv")[["TIME_PERIOD", "OBS_VALUE"]]
    euribor.columns = ["date", "euribor_3m"]

    # 4. Load & Map Annual/Quarterly data
    iso3_to_iso2 = {
        "AUT":"AT","BEL":"BE","CYP":"CY","DEU":"DE","ESP":"ES","EST":"EE",
        "FIN":"FI","FRA":"FR","GRC":"GR","IRL":"IE","ITA":"IT","LTU":"LT",
        "LUX":"LU","LVA":"LV","MLT":"MT","NLD":"NL","PRT":"PT","SVK":"SK","SVN":"SI"
    }

    def load_annual(file_name, val_name):
        df = pd.read_csv(raw_dir / file_name)
        if 'countryiso3code' in df.columns:
            df['country'] = df['countryiso3code'].map(iso3_to_iso2)
        df = df.dropna(subset=['country'])
        return df[['country', 'date', val_name]].copy()

    npl = load_annual("worldbank_npl_ratio.csv", "value").rename(columns={"value": "npl_ratio", "date": "year"})
    capital = load_annual("worldbank_capital_ratio.csv", "value").rename(columns={"value": "capital_ratio", "date": "year"})
    hhi = pd.read_csv(raw_dir / "ssi_hhi.csv")[["REF_AREA", "TIME_PERIOD", "OBS_VALUE"]]
    hhi.columns = ["country", "year", "hhi"]
    hhi['hhi_real'] = True
    
    # GDP (Quarterly Absolute and YoY Growth)
    gdp = pd.read_csv(raw_dir / "eurostat_quarterly_gdp.csv")
    gdp['gdp_year'] = gdp['date'].str[:4].astype(int)
    gdp['gdp_quarter'] = gdp['date'].str[-2:]

    # 5. Merge Strategy
    df = spine.merge(nfc_rates, on=["country", "date"], how="left")
    df = df.merge(hh_rates, on=["country", "date"], how="left")
    df = df.merge(hicp, on=["country", "date"], how="left")
    df = df.merge(unemp, on=["country", "date"], how="left")
    df = df.merge(sov_yields, on=["country", "date"], how="left")
    df = df.merge(loans, on=["country", "date"], how="left")
    df = df.merge(euribor, on=["date"], how="left")

    # Policy Rate (event-driven daily series mapped to monthly spine).
    # We use the start-of-month rate so policy decisions affect the first full
    # month after implementation; dpolicy_rate is computed once at month level.
    policy = pd.read_csv(raw_dir / "ecb_policy_rate_combined.csv")
    policy['date_dt'] = pd.to_datetime(policy['TIME_PERIOD'])
    policy = policy.sort_values('date_dt')
    daily_dates = pd.date_range(start="2002-12-01", end="2025-12-31", freq="D")
    p_spine = pd.DataFrame(index=daily_dates)
    p_spine = p_spine.merge(policy.set_index('date_dt')[['OBS_VALUE']], left_index=True, right_index=True, how='left')
    p_spine['OBS_VALUE'] = p_spine['OBS_VALUE'].ffill()
    monthly_policy = p_spine.resample('MS').first()
    monthly_policy['dpolicy_rate'] = monthly_policy['OBS_VALUE'].diff().round(4)
    monthly_policy['policy_action'] = monthly_policy['dpolicy_rate'].fillna(0).ne(0).astype(int)
    monthly_policy['is_action_window'] = (
        monthly_policy['policy_action']
        .rolling(window=4, min_periods=1)
        .max()
        .astype(int)
    )
    monthly_policy.index = monthly_policy.index.strftime("%Y-%m")
    monthly_policy = monthly_policy.rename_axis('date').rename(columns={'OBS_VALUE': 'policy_rate'})
    df = df.merge(
        monthly_policy[['policy_rate', 'dpolicy_rate', 'is_action_window']],
        on='date',
        how='left'
    )

    # 6. FIX: 12-MONTH LAG FOR ANNUAL VARIABLES (NPL, Capital, HHI)
    df['year'] = df['date'].str[:4].astype(int)
    df['lagged_year'] = df['year'] - 1

    df = df.merge(hhi, left_on=["country", "lagged_year"], right_on=["country", "year"], how="left", suffixes=('', '_drop'))
    df['hhi_real'] = df['hhi_real'].fillna(False)
    df = df.sort_values(['country', 'date'])
    df['hhi'] = df.groupby('country')['hhi'].ffill()
    df['hhi_imputed'] = (~df['hhi_real']) & (df['hhi'].notna())
    
    df = df.merge(npl, left_on=["country", "lagged_year"], right_on=["country", "year"], how="left", suffixes=('', '_npl_drop'))
    df = df.merge(capital, left_on=["country", "lagged_year"], right_on=["country", "year"], how="left", suffixes=('', '_cap_drop'))
    
    df['npl_observed'] = df['npl_ratio'].notna()
    df['capital_observed'] = df['capital_ratio'].notna()
    df['npl_ratio'] = df.groupby('country')['npl_ratio'].ffill()
    df['capital_ratio'] = df.groupby('country')['capital_ratio'].ffill()
    df['npl_stale'] = (~df['npl_observed']) & df['npl_ratio'].notna()
    df['capital_stale'] = (~df['capital_observed']) & df['capital_ratio'].notna()

    # 7. FIX: QUARTERLY GDP PUBLICATION LAG (30-day flash estimate matrix)
    df['month'] = df['date'].str[-2:].astype(int)
    
    def get_published_quarter(row):
        y = row['year']
        m = row['month']
        if m == 1:
            return y - 1, 'Q3'
        elif m in [2, 3, 4]:
            return y - 1, 'Q4'
        elif m in [5, 6, 7]:
            return y, 'Q1'
        elif m in [8, 9, 10]:
            return y, 'Q2'
        elif m in [11, 12]:
            return y, 'Q3'
            
    df[['pub_year', 'pub_quarter']] = df.apply(get_published_quarter, axis=1, result_type='expand')
    
    df = df.merge(gdp[['country', 'gdp_year', 'gdp_quarter', 'nominal_gdp_millions', 'gdp_growth']], 
                  left_on=['country', 'pub_year', 'pub_quarter'], 
                  right_on=['country', 'gdp_year', 'gdp_quarter'], 
                  how='left')

    # 8. FIX: ZLB REGIME SHIFT (Start June 2014 when deposit facility went negative)
    df['is_zlb_era'] = ((df['date'] >= '2014-06') & (df['date'] <= '2022-06')).astype(int)

    # 9. Transformations
    df['hicp_yoy'] = df.groupby("country")["hicp_index"].transform(lambda x: x.pct_change(12) * 100)
    
    de_yields = df[df['country'] == 'DE'][['date', 'sov_yield']].rename(columns={'sov_yield': 'de_yield'})
    df = df.merge(de_yields, on='date', how='left')
    df['sovereign_spread'] = df['sov_yield'] - df['de_yield']
    
    # Log transform loan_to_gdp
    # Note: Using quarterly GDP that updates throughout the year now!
    raw_loan_to_gdp = (df['loan_stock'] / df['nominal_gdp_millions']) * 100
    df['log_loan_to_gdp'] = np.log1p(raw_loan_to_gdp)
    
    df['euribor_vol'] = df.groupby('country')['euribor_3m'].transform(lambda x: x.rolling(3).std())

    # 10. Differenced Dependent Variables
    df['dlending_rate_nfc'] = df.groupby('country')['lending_rate_nfc'].diff()
    df['dlending_rate_hh'] = df.groupby('country')['lending_rate_hh'].diff()

    # 12. Final Audit Cleanup
    drop_cols = [c for c in df.columns if '_drop' in c] + ['hicp_index', 'sov_yield', 'de_yield', 'loan_stock', 'nominal_gdp_millions', 'year', 'lagged_year', 'month', 'pub_year', 'pub_quarter', 'gdp_year', 'gdp_quarter', 'hhi_real']
    df_final = df.drop(columns=drop_cols)

    # Logical Ordering
    ordered_cols = [
        'country', 'date', 
        'lending_rate_nfc', 'dlending_rate_nfc',
        'lending_rate_hh', 'dlending_rate_hh',
        'policy_rate', 'dpolicy_rate', 'is_action_window', 'is_zlb_era',
        'hicp_yoy', 'unemployment', 'gdp_growth', 'log_loan_to_gdp',
        'hhi', 'hhi_imputed', 'npl_ratio', 'npl_stale',
        'capital_ratio', 'capital_stale', 'sovereign_spread',
        'euribor_3m', 'euribor_vol'
    ]
    df_final = df_final[ordered_cols]

    # Save
    df_final = df_final.sort_values(["country", "date"]).reset_index(drop=True)
    validate_panel(df_final, countries, dates)
    output_path = processed_dir / "panel.csv"
    df_final.to_csv(output_path, index=False)
    
    LOGGER.info(f"Final cured panel created at {output_path}")

def validate_panel(df, countries, dates):
    expected_rows = len(countries) * len(dates)
    if len(df) != expected_rows:
        raise ValueError(f"Expected {expected_rows} rows, found {len(df)}")

    duplicate_keys = df.duplicated(["country", "date"]).sum()
    if duplicate_keys:
        raise ValueError(f"Found {duplicate_keys} duplicate country-date rows")

    for col in ["policy_rate", "dpolicy_rate", "is_action_window", "is_zlb_era", "euribor_3m", "euribor_vol"]:
        max_unique = df.groupby("date")[col].nunique(dropna=False).max()
        if max_unique > 1:
            raise ValueError(f"{col} is not month-common across countries")

    month_policy = df.drop_duplicates("date").sort_values("date")
    expected_action = (
        month_policy["dpolicy_rate"]
        .fillna(0)
        .ne(0)
        .astype(int)
        .rolling(window=4, min_periods=1)
        .max()
        .astype(int)
    )
    if not expected_action.reset_index(drop=True).equals(month_policy["is_action_window"].reset_index(drop=True)):
        raise ValueError("is_action_window does not match policy-action month plus three-month carry-forward")

if __name__ == "__main__":
    preprocess_panel()
