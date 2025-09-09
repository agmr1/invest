import pandas as pd
from fredapi import Fred

# Masukkan API Key FRED
fred = Fred(api_key='ccc3eb9171de455046b78b76990927d7')


# Ambil data belanja pemerintah federal (FGEXPND) dan defisit (FYFSD)
gov_spending = fred.get_series('FGEXPND')       # Government Spending
budget_deficit = fred.get_series('FYFSD')       # Federal Deficit

# Gabungkan menjadi DataFrame
df = pd.concat([gov_spending, budget_deficit], axis=1)
df.columns = ['GovSpending', 'BudgetDeficit']

# Tambahkan tahun otomatis
df['Year'] = df.index.year

# Hapus duplikasi tahun jika ada (ambil data terakhir tiap tahun)
df = df.groupby('Year').last().reset_index()

# Nama kebijakan bisa ditambahkan manual/dari dictionary
policy_dict = {
    2020: 'CARES Act',
    2021: 'American Rescue Plan Act',
    2022: 'Infrastructure Investment and Jobs Act',
    2023: 'Tax and Infrastructure Package',
    2024: 'Tariff & Tax Cuts Measures',
    2025: 'Tax Cut & Infrastructure Expansion'
}
df['PolicyName'] = df['Year'].map(policy_dict)
df['PolicyDescription'] = df['PolicyName'].map({
    'CARES Act': 'Paket stimulus COVID-19: bantuan langsung tunai, subsidi UMKM, tambahan pengangguran',
    'American Rescue Plan Act': 'Stimulus ekonomi: cek tunai, bantuan kesehatan, subsidi vaksinasi',
    'Infrastructure Investment and Jobs Act': 'Investasi infrastruktur besar: jalan, jembatan, energi bersih',
    'Tax and Infrastructure Package': 'Pengurangan pajak tertentu dan peningkatan belanja infrastruktur',
    'Tariff & Tax Cuts Measures': 'Peningkatan tarif impor dan pemotongan pajak perusahaan',
    'Tax Cut & Infrastructure Expansion': 'Pemotongan pajak besar-besaran dan peningkatan belanja infrastruktur'
})

# Simpan ke Excel
df.to_excel('Fiscal_Policy_TextOnly.xlsx', index=False)

# Tampilkan seluruh tabel di console
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
print(df)
