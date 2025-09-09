# Install library jika belum
# pip install pandas fredapi matplotlib openpyxl

import pandas as pd
from fredapi import Fred
import matplotlib.pyplot as plt

# Masukkan API Key FRED Anda (32 karakter)
fred = Fred(api_key='ccc3eb9171de455046b78b76990927d7')

# 1. GDP (Gross Domestic Product)
gdp = fred.get_series('GDP')

# 2. CPI (Consumer Price Index)
cpi = fred.get_series('CPIAUCSL')

# 3. PPI (Producer Price Index)
ppi = fred.get_series('PPIACO')

# 4. Unemployment Rate
unemployment = fred.get_series('UNRATE')

# 5. Federal Funds Rate (Suku bunga acuan)
fed_rate = fred.get_series('FEDFUNDS')

# 6. Kebijakan fiskal: Government Spending
gov_spending = fred.get_series('FGEXPND')  # Federal Government Current Expenditures

# 7. Kebijakan fiskal: Tax Revenue
tax_revenue = fred.get_series('FYGFG_TAX')  # Federal Government Tax Receipts

# 8. Neraca perdagangan (Trade Balance)
trade_balance = fred.get_series('NETEXP')  # Net Exports of Goods and Services

# Gabungkan semua data dalam satu DataFrame
macro_data = pd.concat([
    gdp, cpi, ppi, unemployment, fed_rate, gov_spending, tax_revenue, trade_balance
], axis=1)

macro_data.columns = [
    'GDP', 'CPI', 'PPI', 'Unemployment', 'FedRate', 
    'GovSpending', 'TaxRevenue', 'TradeBalance'
]

# Tampilkan data terbaru
print(macro_data.tail())

# Simpan ke Excel
macro_data.to_excel('macro_data_full.xlsx')

# Visualisasi sederhana
macro_data.plot(subplots=True, figsize=(14,12), title="Indikator Ekonomi & Kebijakan AS")
plt.tight_layout()
plt.show()
