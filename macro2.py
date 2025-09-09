import pandas as pd
from fredapi import Fred
import requests
from bs4 import BeautifulSoup

# ---------------------------
# 1. Ambil data fiskal dari FRED
# ---------------------------
fred = Fred(api_key='ccc3eb9171de455046b78b76990927d7')

# Belanja pemerintah federal dan defisit
gov_spending = fred.get_series('FGEXPND')   # Government Spending
budget_deficit = fred.get_series('FYFSD')   # Federal Deficit

# Gabungkan menjadi DataFrame
df = pd.concat([gov_spending, budget_deficit], axis=1)
df.columns = ['GovSpending', 'BudgetDeficit']

# Tambahkan tahun otomatis
df['Year'] = df.index.year
df = df.groupby('Year').last().reset_index()

# ---------------------------
# 2. Ambil deskripsi kebijakan fiskal terbaru (scraping White House)
# ---------------------------
policy_url = 'https://www.whitehouse.gov/omb/budget/'  # contoh halaman resmi
response = requests.get(policy_url)
soup = BeautifulSoup(response.content, 'html.parser')

# Contoh sederhana: ambil deskripsi kebijakan dari paragraf
policy_elements = soup.find_all('p')  # ambil semua paragraf
policies_desc = [el.get_text(strip=True) for el in policy_elements if len(el.get_text(strip=True)) > 20]

# Mapping deskripsi kebijakan ke tahun (otomatis, jika jumlah deskripsi lebih pendek, isi dengan string kosong)
df['PolicyDescription'] = [policies_desc[i] if i < len(policies_desc) else '' for i in range(len(df))]

# ---------------------------
# 3. Simpan ke Excel
# ---------------------------
df.to_excel('Fiscal_Policy_OnlyDescription.xlsx', index=False)

# ---------------------------
# 4. Tampilkan tabel di console
# ---------------------------
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
print(df)
