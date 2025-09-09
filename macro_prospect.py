import pandas as pd
from fredapi import Fred

# ---------------------------
# 1. Ambil data makro otomatis dari FRED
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
df['Gov_Spending_Growth'] = df['Gov_Spending'].pct_change() * 100  # dalam %

# ---------------------------
# 2. Definisikan sektor & scoring otomatis
# ---------------------------
sectors = ['Consumer Goods', 'Industrials', 'Financials', 'Technology', 'Energy', 'Exporters']

def sector_score(row, sector):
    score = 0
    if sector == 'Consumer Goods':
        score += 1 if row['GDP_Growth'] > 2 else 0
        score += 1 if row['Inflation'] < 5 else 0
    elif sector == 'Industrials':
        score += 1 if row['Gov_Spending_Growth'] > 3 else 0   # perbaikan
    elif sector == 'Financials':
        score += 1 if row['Interest_Rate'] > 3 else 0
    elif sector == 'Technology':
        score += 1 if row['GDP_Growth'] > 2 else 0
    elif sector == 'Energy':
        score += 1 if row['Trade_Balance'] > 0 else 0
    elif sector == 'Exporters':
        score += 1 if row['Trade_Balance'] > 0 else 0
    return score

# ---------------------------
# 3. Buat tabel prospek sektor otomatis per tahun
# ---------------------------
prospects = []
for _, row in df.iterrows():
    year = row['Year']
    for sec in sectors:
        score = sector_score(row, sec)
        if score >= 2:
            prospect = 'High'
        elif score == 1:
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
# 4. Simpan & tampilkan
# ---------------------------
df_prospect.to_excel('Macro_Sector_Prospects_Fixed.xlsx', index=False)
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
print(df_prospect)