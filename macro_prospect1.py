import pandas as pd
from fredapi import Fred

# ---------------------------
# 1. Ambil data makro dari FRED
# ---------------------------
fred = Fred(api_key='ccc3eb9171de455046b78b76990927d7')

gdp = fred.get_series('A191RO1Q156NBEA')        # GDP quarterly growth
cpi = fred.get_series('CPIAUCSL')              # CPI
interest_rate = fred.get_series('FEDFUNDS')    # Federal Funds Rate
gov_spending = fred.get_series('FGEXPND')      # Government Spending
trade_balance = fred.get_series('NETEXP')      # Trade Balance

df = pd.concat([gdp, cpi, interest_rate, gov_spending, trade_balance], axis=1)
df.columns = ['GDP_Growth', 'Inflation', 'Interest_Rate', 'Gov_Spending', 'Trade_Balance']
df['Year'] = df.index.year
df = df.groupby('Year').last().reset_index()

# Hitung pertumbuhan Gov_Spending antar tahun
df['Gov_Spending_Growth'] = df['Gov_Spending'].pct_change() * 100  # %

# ---------------------------
# 2. Skor relatif per indikator
# ---------------------------
# Fungsi min-max scaling untuk skor 0-2
def score_rel(value, col):
    min_val = df[col].min()
    max_val = df[col].max()
    if pd.isna(value):
        return 0
    if max_val == min_val:
        return 1
    rel = (value - min_val) / (max_val - min_val)
    # Skor 0-2
    if rel >= 0.66:
        return 2
    elif rel >= 0.33:
        return 1
    else:
        return 0

# ---------------------------
# 3. Definisikan sektor & hitung skor
# ---------------------------
sectors = ['Consumer Goods', 'Industrials', 'Financials', 'Technology', 'Energy', 'Exporters']

def sector_score(row, sector):
    score = 0
    if sector in ['Consumer Goods', 'Technology']:
        score += score_rel(row['GDP_Growth'], 'GDP_Growth')
    if sector == 'Consumer Goods':
        score += 2 - score_rel(row['Inflation'], 'Inflation')  # inflation rendah lebih baik
    if sector == 'Industrials':
        score += score_rel(row['Gov_Spending_Growth'], 'Gov_Spending_Growth')
    if sector == 'Financials':
        score += score_rel(row['Interest_Rate'], 'Interest_Rate')
    if sector in ['Energy', 'Exporters']:
        score += score_rel(row['Trade_Balance'], 'Trade_Balance')
    return score

# ---------------------------
# 4. Buat tabel prospek sektor otomatis per tahun
# ---------------------------
prospects = []
for _, row in df.iterrows():
    year = row['Year']
    for sec in sectors:
        score = sector_score(row, sec)
        if score >= 3:
            prospect = 'High'
        elif score >= 2:
            prospect = 'Medium'
        else:
            prospect = 'Low'
        prospects.append({
            'Year': year,
            'Sector': sec,
            'Score': score,
            'Prospect': prospect
        })

df_prospect = pd.DataFrame(prospects)

# ---------------------------
# 5. Simpan & tampilkan
# ---------------------------
df_prospect.to_excel('Macro_Sector_Prospects_Realistic_Final.xlsx', index=False)
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
print(df_prospect)
