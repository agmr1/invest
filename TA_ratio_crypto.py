import requests
import pandas as pd

# Ganti dengan API Key Anda
API_KEY = 'YOUR_API_KEY'

# Ambil data 100 koin teratas dari CoinGecko
url = f'https://api.coingecko.com/api/v3/coins/markets'
params = {
    'vs_currency': 'usd',
    'order': 'market_cap_desc',
    'per_page': 100,
    'page': 1,
    'sparkline': 'false'
}
response = requests.get(url, params=params)
data = response.json()

# Filter koin yang bukan stablecoin dan token wrapped
exclude_symbols = ['usdt', 'busd', 'usdc', 'dai', 'tusd', 'xaut', 'paxg', 'sdt', 'susd', 'usdp']
filtered_data = [coin for coin in data if coin['id'] not in exclude_symbols]

# Ambil ID koin untuk permintaan harga historis
coin_ids = [coin['id'] for coin in filtered_data]

# Ambil harga historis 90 hari terakhir
prices = {}
for coin_id in coin_ids:
    url = f'https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart'
    params = {
        'vs_currency': 'usd',
        'days': '90',
        'localization': 'false'
    }
    response = requests.get(url, params=params)
    market_data = response.json()
    if 'prices' in market_data:
        prices[coin_id] = [price[1] for price in market_data['prices']]

# Hitung persentase perubahan harga 90 hari
performance = {}
for coin_id, price_list in prices.items():
    if len(price_list) > 0:
        start_price = price_list[0]
        end_price = price_list[-1]
        performance[coin_id] = ((end_price - start_price) / start_price) * 100

# Hitung jumlah koin yang outperform Bitcoin
btc_performance = performance.get('bitcoin', 0)
outperform_count = sum(1 for perf in performance.values() if perf > btc_performance)

# Hitung Altcoin Season Index
altcoin_season_index = (outperform_count / len(performance)) * 100

# Tentukan fase pasar
if altcoin_season_index >= 75:
    market_phase = 'Altcoin Season'
elif altcoin_season_index <= 25:
    market_phase = 'Bitcoin Season'
else:
    market_phase = 'Mixed / Neutral'

# Tampilkan hasil
print(f'Altcoin Season Index: {altcoin_season_index:.2f}%')
print(f'Market Phase: {market_phase}')

##############################
import yfinance as yf

# Ambil data 2 hari terakhir BTC
btc = yf.Ticker("BTC-USD")
data = btc.history(period="2d")

if len(data) < 2:
    print("Data tidak cukup")
else:
    # Hitung persentase perubahan 1D
    change = (data['Close'][-1] - data['Close'][-2]) / data['Close'][-2] * 100

    # Proxy long/short ratio
    if change > 0:
        long_pct = 60 + min(change, 20)  # naik → long dominan, cap max 80%
        short_pct = 100 - long_pct
    elif change < 0:
        short_pct = 60 + min(-change, 20)  # turun → short dominan, cap max 80%
        long_pct = 100 - short_pct
    else:
        long_pct = short_pct = 50

    print(f"BTC 1D Change        : {change:.2f}%")
    print(f"BTC 1D Long Ratio    : {long_pct:.2f}%")
    print(f"BTC 1D Short Ratio   : {short_pct:.2f}%")
