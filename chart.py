"""
1D Market Change Script (Python)
--------------------------------
Mengambil data harga terakhir dan menghitung persentase perubahan 1 hari (1D)
untuk indeks, saham, crypto, FX, dan emas.

Simbol yang tersedia:
- Indeks / ETF: SPX, QQQ, VT, VWO
- Saham: NVDA, TSLA, GOOGL, MSFT, META
- Crypto: BTC, ETH
- FX: USD/IDR
- Emas: PAXG (token emas)

Dependencies:
    pip install yfinance pandas
"""

import yfinance as yf
import math

# Daftar simbol beserta ticker Yahoo Finance
tickers = {
    "SPX": "^GSPC",
    "QQQ": "QQQ",
    "VT": "VT",
    "VWO": "VWO",
    "NVDA": "NVDA",
    "TSLA": "TSLA",
    "GOOGL": "GOOGL",
    "MSFT": "MSFT",
    "META": "META",
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "USD/IDR": "USDIDR=X",
    "PAXG": "PAXG-USD"  # Token emas
}

def format_pct(x):
    if x is None or math.isnan(x):
        return "n/a"
    sign = "+" if x >= 0 else ""
    return f"{sign}{x:.2f}%"

def get_1d_change(ticker):
    try:
        data = yf.Ticker(ticker).history(period="2d")
        if len(data) < 2:
            return None, None, None
        prev_close = data["Close"].iloc[-2]
        last = data["Close"].iloc[-1]
        change_pct = (last - prev_close) / prev_close * 100
        return last, prev_close, change_pct
    except Exception:
        return None, None, None

# Print header
print(f"{'Symbol':<8} {'Last':>12} {'Prev Close':>12} {'Change %':>10}")
print("-" * 46)

for name, ticker in tickers.items():
    last, prev_close, change_pct = get_1d_change(ticker)
    change_str = format_pct(change_pct)
    last_str = f"{last:.2f}" if last is not None else "n/a"
    prev_str = f"{prev_close:.2f}" if prev_close is not None else "n/a"
    print(f"{name:<8} {last_str:>12} {prev_str:>12} {change_str:>10}")
