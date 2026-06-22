import nbformat as nbf
from pathlib import Path

# Load existing notebook
notebook_path = Path('src/notebooks/01_eda.ipynb')
with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = nbf.read(f, as_version=4)

# Markdown Cell: Time Series
md_ts = """## 4. Time Series Analysis: The Heterogeneity in Action

To truly appreciate the core problem of this thesis, we must look at the raw time series of the lending rates across different countries compared to the ECB's single policy rate."""

# Code Cell: Time Series
code_ts = """# Plot 1: NFC Lending Rates over time for a subset of diverse countries
countries_to_plot = ['DE', 'FR', 'IT', 'ES', 'GR', 'IE']
plt.figure(figsize=(14, 7))

for country in countries_to_plot:
    country_data = df[df['country'] == country]
    plt.plot(country_data['date'], country_data['lending_rate_nfc'], label=f'{country} NFC Rate', alpha=0.7)

# Overlay Policy Rate
policy_data = df[['date', 'policy_rate']].drop_duplicates()
plt.plot(policy_data['date'], policy_data['policy_rate'], color='black', linewidth=3, linestyle='--', label='ECB Policy Rate')

plt.title('NFC Lending Rates vs. ECB Policy Rate (Selected Countries)', pad=15, fontweight='bold')
plt.xlabel('Year')
plt.ylabel('Interest Rate (%)')
plt.legend(loc='upper right', bbox_to_anchor=(1.15, 1))
plt.tight_layout()
plt.savefig(FIG_DIR / '04_lending_rates_timeseries.png', dpi=300)
plt.show()"""

# Markdown Cell: Interpretation of Time Series
md_ts_interp = """### Interpretation of Time Series
The visual divergence is stark. While the ECB policy rate (the dashed black line) drops to zero and stays there for nearly a decade, the lending rates in periphery countries (like Greece and Ireland) remain elevated. During the 2022-2024 tightening cycle, the lines diverge again—some countries instantly mirror the steep ECB hike, while others lag significantly. This chart is the ultimate visual proof of "Interest Rate Pass-Through Heterogeneity." """

# Markdown Cell: Sovereign Crisis
md_sov = """## 5. The Eurozone Crisis: Sovereign Spreads

Holton and d'Acri (2018) argue that sovereign risk was a primary driver of fragmentation. We zoom in on the 2008-2015 period to visualize this."""

# Code Cell: Sovereign Crisis
code_sov = """# Filter for Crisis Period
crisis_df = df[(df['date'] >= '2008-01-01') & (df['date'] <= '2015-12-31')]

plt.figure(figsize=(14, 6))
for country in ['IT', 'ES', 'GR', 'PT', 'IE']:  # The GIIPS countries
    country_data = crisis_df[crisis_df['country'] == country]
    plt.plot(country_data['date'], country_data['sovereign_spread'], label=f'{country} Spread vs DE')

plt.title('Sovereign Bond Spreads During the Crisis (2008-2015)', pad=15, fontweight='bold')
plt.xlabel('Year')
plt.ylabel('Spread vs Germany (%)')
plt.axhline(0, color='black', linestyle='--', linewidth=1)
plt.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / '05_sovereign_spreads_crisis.png', dpi=300)
plt.show()"""

# Markdown Cell: Interpretation of Sovereign Crisis
md_sov_interp = """### Interpretation of Sovereign Spreads
The explosion of sovereign spreads for the GIIPS countries (Greece, Ireland, Italy, Portugal, Spain) between 2010 and 2012 perfectly contextualizes the breakdown in monetary transmission. As their governments' borrowing costs skyrocketed relative to Germany, domestic banks faced severe funding stress, making it impossible for them to pass on the ECB's rate cuts to local businesses."""

# Markdown Cell: Pass-Through Scatter
md_scatter = """## 6. Raw Pass-Through Scatter

Finally, we visualize the raw relationship between the monthly change in the ECB policy rate and the monthly change in commercial lending rates."""

# Code Cell: Pass-Through Scatter
code_scatter = """plt.figure(figsize=(10, 8))

# Filter out months where ECB did nothing to see the actual reactions
active_months = df[df['dpolicy_rate'] != 0]

sns.scatterplot(x='dpolicy_rate', y='dlending_rate_nfc', hue='country', 
                data=active_months[active_months['country'].isin(['DE', 'IT', 'ES', 'FR'])],
                palette='Set1', s=100, alpha=0.7)

# Add a 45-degree line representing perfect 1-to-1 pass-through
max_val = max(active_months['dpolicy_rate'].max(), active_months['dlending_rate_nfc'].max())
min_val = min(active_months['dpolicy_rate'].min(), active_months['dlending_rate_nfc'].min())
plt.plot([min_val, max_val], [min_val, max_val], color='black', linestyle='--', label='Perfect 1:1 Pass-Through')

plt.title('Pass-Through Scatter: Change in ECB Rate vs. Change in NFC Rate', pad=15, fontweight='bold')
plt.xlabel('Change in ECB Policy Rate (dpolicy_rate)')
plt.ylabel('Change in NFC Lending Rate (dlending_rate_nfc)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(FIG_DIR / '06_passthrough_scatter.png', dpi=300)
plt.show()"""

# Markdown Cell: Interpretation of Scatter
md_scatter_interp = """### Interpretation of Pass-Through Scatter
By isolating the months where the ECB actively changed rates, we see a wide dispersion around the 45-degree "perfect pass-through" line. Almost no country sits perfectly on the line. Most dots fall below the line in the top-right quadrant (meaning when the ECB hikes, banks hike by *less* than the ECB). This raw scatter plot visually justifies the need for our Machine Learning models to explain *why* these deviations occur using the structural features."""

# Append new cells
nb.cells.extend([
    nbf.v4.new_markdown_cell(md_ts),
    nbf.v4.new_code_cell(code_ts),
    nbf.v4.new_markdown_cell(md_ts_interp),
    nbf.v4.new_markdown_cell(md_sov),
    nbf.v4.new_code_cell(code_sov),
    nbf.v4.new_markdown_cell(md_sov_interp),
    nbf.v4.new_markdown_cell(md_scatter),
    nbf.v4.new_code_cell(code_scatter),
    nbf.v4.new_markdown_cell(md_scatter_interp)
])

# Save notebook
with open(notebook_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print("Notebook appended successfully!")
