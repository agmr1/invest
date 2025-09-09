# Install library jika belum
# pip install pandas fredapi matplotlib

import pandas as pd
from fredapi import Fred
import matplotlib.pyplot as plt

# Masukkan API Key FRED Anda
fred = Fred(api_key='ccc3eb9171de455046b78b76990927d7')

# Contoh indikator ekonomi:
# 1. GDP
gdp = fred.get_series('GDP')  # Gross Domestic Product

# 2. CPI (Consumer Price Index)
cpi = fred.get_series('CPIAUCSL')

# 3. PPI (Producer Price Index)
ppi = fred.get_series('PPIACO')

# 4. Unemployment Rate
unemployment = fred.get_series('UNRATE')

# 5. Federal Funds Rate (Suku bunga acuan)
fed_rate = fred.get_series('FEDFUNDS')

# Gabungkan semua data dalam satu DataFrame
macro_data = pd.concat([gdp, cpi, ppi, unemployment, fed_rate], axis=1)
macro_data.columns = ['GDP', 'CPI', 'PPI', 'Unemployment', 'FedRate']

# Tampilkan data terbaru
print(macro_data.tail())

# Simpan ke Excel
macro_data.to_excel('macro_data.xlsx')

# Visualisasi sederhana
macro_data.plot(subplots=True, figsize=(12,10), title="Indikator Ekonomi AS")
plt.tight_layout()
plt.show()
