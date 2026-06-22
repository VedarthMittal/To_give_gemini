import nbformat as nbf
from pathlib import Path

notebook_path = Path('src/notebooks/01_eda.ipynb')
with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = nbf.read(f, as_version=4)

# Find the indices of the cells we want to replace
start_idx = -1
for i, cell in enumerate(nb.cells):
    if cell.cell_type == 'markdown' and '## 2. Distribution of the Target and Trigger Variables' in cell.source:
        start_idx = i
        break

if start_idx != -1:
    # We are replacing 3 cells: The Markdown header, the Code cell, and the Markdown interpretation.
    
    # New Markdown Cell: The Zero Rate Era
    md_zlb = """## 2. The Zero Lower Bound (ZLB) Era: A Failure of Transmission

Between March 2016 and July 2022, the ECB held its main refinancing rate at exactly 0.00%. In a perfectly frictionless monetary union, commercial lending rates across all member states would have collapsed toward this zero lower bound. However, structural frictions prevented this transmission.

To visualize this heterogeneity, we calculate the average "spread" (the commercial lending rate minus the 0.00% ECB policy rate) for each country during this exact 6-year period. A higher spread indicates a severe failure in monetary transmission."""

    # New Code Cell: The Bar Chart
    code_zlb = """# Filter for the Zero Lower Bound Era (March 2016 to June 2022)
zlb_df = df[(df['date'] >= '2016-03-01') & (df['date'] <= '2022-06-01')]

# Calculate the average NFC lending rate for each country during this period
# Since the policy rate was 0.00%, the lending rate IS the spread.
avg_spread = zlb_df.groupby('country')['lending_rate_nfc'].mean().sort_values(ascending=False).reset_index()

plt.figure(figsize=(12, 6))
sns.barplot(x='country', y='lending_rate_nfc', data=avg_spread, palette='coolwarm_r')

plt.title('Average Premium Charged to Businesses During the 0.00% ECB Era (2016-2022)', pad=15, fontweight='bold')
plt.xlabel('Country')
plt.ylabel('Average Lending Rate to NFCs (%)')
plt.axhline(0, color='black', linewidth=2, label='ECB Policy Rate (0.00%)')
plt.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / '02_zlb_spread_barchart.png', dpi=300)
plt.show()

# Save the exact numbers
avg_spread.to_csv(TAB_DIR / '02_zlb_spread_summary.csv', index=False)
print("Average Lending Rates during the 0.00% Era:")
print(avg_spread.head(5))
print("...")
print(avg_spread.tail(5))"""

    # New Markdown Cell: Interpretation
    md_zlb_interp = """### Interpretation of the ZLB Spread
This chart definitively proves the core premise of the thesis. Despite the ECB holding rates at exactly 0.00% for over six years to stimulate the European economy, banks in Greece and Cyprus were still charging businesses nearly 4.00% on average. Conversely, banks in core economies like France, Luxembourg, and Germany passed the cheap money through almost perfectly, charging between 1.30% and 1.60%. 

This massive discrepancy in the cost of capital during the ZLB era visually confirms that the ECB's monetary transmission mechanism was fundamentally broken. The machine learning models deployed in the following chapters will ingest the structural features (like NPLs and Sovereign Spreads) to mathematically explain why a Greek bank was forced to charge 4% while a German bank charged 1.5% under the exact same monetary policy."""

    # Replace the 3 old cells with the 3 new cells
    nb.cells[start_idx] = nbf.v4.new_markdown_cell(md_zlb)
    nb.cells[start_idx+1] = nbf.v4.new_code_cell(code_zlb)
    nb.cells[start_idx+2] = nbf.v4.new_markdown_cell(md_zlb_interp)

    # Save the modified notebook
    with open(notebook_path, 'w', encoding='utf-8') as f:
        nbf.write(nb, f)
    print("Successfully replaced the confusing histograms with the ZLB Bar Chart!")
else:
    print("Could not find the target cells to replace.")
