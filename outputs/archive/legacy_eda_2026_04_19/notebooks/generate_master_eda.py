import nbformat as nbf
from pathlib import Path

nb = nbf.v4.new_notebook()

md_intro = """# Phase 2: Master Exploratory Data Analysis
**Author:** Vedarth Mittal
**Dataset:** `data/processed/panel.csv` (Finalized 21 columns, 12-month lagged structural variables, Eurostat quarterly GDP publication lags).

This notebook executes the formal Exploratory Data Analysis. It flows from basic distributions and summary statistics, to visual narrative proofs of pass-through heterogeneity, ending with diagnostic checks (VIF)."""

code_setup = """import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_context("paper", font_scale=1.2)

PROJECT_ROOT = Path.cwd().resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "panel.csv"
FIG_DIR = PROJECT_ROOT / "outputs" / "figures"
TAB_DIR = PROJECT_ROOT / "outputs" / "tables"

FIG_DIR.mkdir(parents=True, exist_ok=True)
TAB_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_PATH)
df['date'] = pd.to_datetime(df['date'])
print(f"Master Panel loaded successfully. Shape: {df.shape}")
"""

md_stats = """## 1. Descriptive Statistics
**[DRAFT INTERPRETATION FOR REVIEW]**
*This table provides the fundamental mean, standard deviation, minimum, and maximum for all numerical variables across the 2003-2025 panel. It highlights the vast disparities in the dataset—such as sovereign spreads ranging from negative values up to severe crisis peaks, and unemployment ranging from structural lows to nearly 30% during regional crises.*"""

code_stats = """desc_stats = df.describe().T[['count', 'mean', 'std', 'min', 'max']]
desc_stats.to_csv(TAB_DIR / '01_descriptive_statistics.csv')
desc_stats"""

md_missing = """## 2. Missingness Analysis
**[DRAFT INTERPRETATION FOR REVIEW]**
*The missingness profile confirms our methodological expectations. Structural variables (NPL and Capital ratios) exhibit ~25% missingness, accurately reflecting the absence of harmonized European bank health reporting prior to the Single Supervisory Mechanism (SSM). This is preserved as natural missingness to avoid look-ahead bias and synthetic variance.*"""

code_missing = """missing_pct = (df.isnull().mean() * 100).sort_values(ascending=False)
missing_df = missing_pct[missing_pct > 0].reset_index()
missing_df.columns = ['Variable', 'Missing Percentage (%)']
missing_df.to_csv(TAB_DIR / '02_missingness_summary.csv', index=False)

plt.figure(figsize=(10, 6))
sns.barplot(x='Missing Percentage (%)', y='Variable', data=missing_df, palette="Reds_r")
plt.title('Percentage of Missing Values per Variable', pad=15, fontweight='bold')
plt.tight_layout()
plt.savefig(FIG_DIR / '01_missingness_barchart.png', dpi=300)
plt.show()"""

md_dist = """## 3. Target vs. Trigger Distributions
**[DRAFT INTERPRETATION FOR REVIEW]**
*The ECB policy rate changes (the trigger) are highly discrete and zero-inflated, reflecting the central bank's tendency to hold rates constant for extended periods. In stark contrast, commercial lending rate changes (the target) exhibit a continuous, near-normal distribution with significant variance. This visual mismatch is the foundation of the thesis: commercial banks constantly adjust rates based on local structural conditions, independent of the ECB's static baseline.*"""

code_dist = """fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.histplot(df['dpolicy_rate'].dropna(), bins=50, color='crimson', kde=True, ax=axes[0])
axes[0].set_title('ECB Policy Rate Changes (Trigger)', fontweight='bold')
sns.histplot(df['dlending_rate_nfc'].dropna(), bins=50, color='navy', kde=True, ax=axes[1])
axes[1].set_title('NFC Lending Rate Changes (Target)', fontweight='bold')
plt.tight_layout()
plt.savefig(FIG_DIR / '02_target_distributions.png', dpi=300)
plt.show()"""

md_log = """## 4. The Luxembourg Outlier (Log Transformation)
**[DRAFT INTERPRETATION FOR REVIEW]**
*The raw Loan-to-GDP ratio exhibited extreme right-skewness, driven entirely by Luxembourg's massive international banking sector (exceeding 700% of GDP). Applying a log(1+x) transformation successfully normalizes this distribution, preventing tree-based ML algorithms from allocating disproportionate feature importance to a single financial center while preserving relative cross-country depth.*"""

code_log = """fig, ax = plt.subplots(figsize=(10, 5))
sns.histplot(df['log_loan_to_gdp'].dropna(), bins=50, kde=True, color='purple', ax=ax)
ax.set_title('Distribution of Log-Transformed Loan-to-GDP Ratio', fontweight='bold')
plt.tight_layout()
plt.savefig(FIG_DIR / '03_log_loan_to_gdp_dist.png', dpi=300)
plt.show()"""

md_ts = """## 5. Time Series Analysis: Heterogeneity in Action
**[DRAFT INTERPRETATION FOR REVIEW]**
*This overlay visually proves interest rate pass-through heterogeneity. While the ECB policy rate (dashed black line) dropped to zero and remained static for a decade, lending rates in periphery countries remained elevated. During the 2022-2024 tightening cycle, the speed and magnitude of commercial bank reactions diverged significantly across member states.*"""

code_ts = """countries_to_plot = ['DE', 'FR', 'IT', 'ES', 'GR', 'IE']
plt.figure(figsize=(14, 7))
for country in countries_to_plot:
    country_data = df[df['country'] == country]
    plt.plot(country_data['date'], country_data['lending_rate_nfc'], label=f'{country} NFC Rate', alpha=0.7)

policy_data = df[['date', 'policy_rate']].drop_duplicates()
plt.plot(policy_data['date'], policy_data['policy_rate'], color='black', linewidth=3, linestyle='--', label='ECB Policy Rate')
plt.title('NFC Lending Rates vs. ECB Policy Rate (Selected Countries)', pad=15, fontweight='bold')
plt.legend(loc='upper right', bbox_to_anchor=(1.15, 1))
plt.tight_layout()
plt.savefig(FIG_DIR / '04_lending_rates_timeseries.png', dpi=300)
plt.show()"""

md_zlb = """## 6. The Zero Lower Bound (ZLB) Era Spreads
**[DRAFT INTERPRETATION FOR REVIEW]**
*Between June 2014 and mid-2022, the ECB pushed rates to zero (or negative). In a frictionless union, commercial rates would converge toward this bound. Instead, banks in vulnerable economies (Greece, Cyprus) charged massive premiums to local businesses, while core economies passed the cheap money through effectively. This spread quantifies the exact failure of monetary transmission during the ZLB era.*"""

code_zlb = """zlb_df = df[(df['date'] >= '2014-06-01') & (df['date'] <= '2022-06-01')]
avg_spread = zlb_df.groupby('country')['lending_rate_nfc'].mean().sort_values(ascending=False).reset_index()

plt.figure(figsize=(12, 6))
sns.barplot(x='country', y='lending_rate_nfc', data=avg_spread, palette='coolwarm_r')
plt.title('Average Premium Charged to Businesses During the ZLB Era (2014-2022)', pad=15, fontweight='bold')
plt.axhline(0, color='black', linewidth=2, label='ECB Policy Rate (0.00%)')
plt.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / '05_zlb_spread_barchart.png', dpi=300)
plt.show()"""

md_sov = """## 7. The Eurozone Crisis: Sovereign Spreads
**[DRAFT INTERPRETATION FOR REVIEW]**
*Focusing on the 2008-2015 period, the explosion of sovereign bond spreads for the GIIPS countries relative to Germany highlights the "Bank-Sovereign Doom Loop." As government borrowing costs skyrocketed, domestic banks faced severe funding stress, mathematically paralyzing their ability to pass ECB rate cuts through to the real economy.*"""

code_sov = """crisis_df = df[(df['date'] >= '2008-01-01') & (df['date'] <= '2015-12-31')]
plt.figure(figsize=(14, 6))
for country in ['IT', 'ES', 'GR', 'PT', 'IE']:
    country_data = crisis_df[crisis_df['country'] == country]
    plt.plot(country_data['date'], country_data['sovereign_spread'], label=f'{country} Spread vs DE')

plt.title('Sovereign Bond Spreads During the Crisis (2008-2015)', pad=15, fontweight='bold')
plt.axhline(0, color='black', linestyle='--', linewidth=1)
plt.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / '06_sovereign_spreads_crisis.png', dpi=300)
plt.show()"""

md_corr = """## 8. Linear Correlation Matrix
**[DRAFT INTERPRETATION FOR REVIEW]**
*The linear correlations establish the baseline economic relationships. While the policy rate change acts as the primary positive signal (+0.26), structural frictions such as NPLs, sovereign spreads, and Euribor volatility universally exhibit negative correlations with the target. The weakness of these absolute linear correlations mathematically justifies the deployment of non-linear machine learning models to capture compounded, higher-order interaction effects.*"""

code_corr = """corr_cols = ['dlending_rate_nfc', 'dpolicy_rate', 'hicp_yoy', 'unemployment', 'gdp_growth', 
             'log_loan_to_gdp', 'hhi', 'npl_ratio', 'capital_ratio', 'sovereign_spread', 'euribor_vol']
corr_matrix = df[corr_cols].corr()
corr_matrix.to_csv(TAB_DIR / '03_correlation_matrix.csv')

plt.figure(figsize=(12, 8))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt=".2f", cmap='coolwarm', 
            vmin=-1, vmax=1, center=0, square=True, linewidths=.5, cbar_kws={"shrink": .7})
plt.title('Linear Correlation Matrix: Target vs. Features', pad=20, fontweight='bold')
plt.tight_layout()
plt.savefig(FIG_DIR / '07_correlation_heatmap.png', dpi=300)
plt.show()"""

md_vif = """## 9. Diagnostics: VIF Test (Multicollinearity)
**[DRAFT INTERPRETATION FOR REVIEW]**
*To address potential omitted variable bias without introducing severe multicollinearity, both Unemployment (economic slack) and GDP Growth (economic speed) were included. The Variance Inflation Factor (VIF) between these two macro controls is calculated below. A VIF of 1.13 is well below the standard threshold of 5.0, proving they are statistically distinct and can safely co-exist in the econometric baseline.*"""

code_vif = """clean_df = df[['unemployment', 'gdp_growth']].dropna()
corr = clean_df['unemployment'].corr(clean_df['gdp_growth'])
vif = 1 / (1 - corr**2)
print(f"Correlation (Unemployment vs GDP Growth): {corr:.3f}")
print(f"Variance Inflation Factor (VIF): {vif:.3f}")"""

nb.cells = [
    nbf.v4.new_markdown_cell(md_intro),
    nbf.v4.new_code_cell(code_setup),
    nbf.v4.new_markdown_cell(md_stats),
    nbf.v4.new_code_cell(code_stats),
    nbf.v4.new_markdown_cell(md_missing),
    nbf.v4.new_code_cell(code_missing),
    nbf.v4.new_markdown_cell(md_dist),
    nbf.v4.new_code_cell(code_dist),
    nbf.v4.new_markdown_cell(md_log),
    nbf.v4.new_code_cell(code_log),
    nbf.v4.new_markdown_cell(md_ts),
    nbf.v4.new_code_cell(code_ts),
    nbf.v4.new_markdown_cell(md_zlb),
    nbf.v4.new_code_cell(code_zlb),
    nbf.v4.new_markdown_cell(md_sov),
    nbf.v4.new_code_cell(code_sov),
    nbf.v4.new_markdown_cell(md_corr),
    nbf.v4.new_code_cell(code_corr),
    nbf.v4.new_markdown_cell(md_vif),
    nbf.v4.new_code_cell(code_vif)
]

output_file = Path('src/notebooks/01_master_eda.ipynb')
with open(output_file, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print("Master EDA notebook generated successfully!")
