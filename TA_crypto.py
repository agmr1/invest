import yfinance as yf

# Ambil data BTC-USD 1 hari terakhir
ticker = "BTC-USD"
data = yf.Ticker(ticker).history(period="2d")  # 2 hari supaya ada data previous close
if len(data) < 2:
    print("Data tidak cukup")
else:
    # Ambil harga yesterday (sebagai acuan untuk hari ini)
    last_day = data.iloc[-2]
    high = last_day['High']
    low = last_day['Low']
    close = last_day['Close']

    # Hitung pivot point
    PP = (high + low + close) / 3
    R1 = 2*PP - low
    S1 = 2*PP - high
    R2 = PP + (high - low)
    S2 = PP - (high - low)
    R3 = high + 2*(PP - low)
    S3 = low - 2*(high - PP)

    print("BTC 1D Support & Resistance Levels:")
    print(f"Pivot Point (PP): {PP:.2f}")
    print(f"Resistance 1 (R1): {R1:.2f}")
    print(f"Resistance 2 (R2): {R2:.2f}")
    print(f"Resistance 3 (R3): {R3:.2f}")
    print(f"Support 1 (S1): {S1:.2f}")
    print(f"Support 2 (S2): {S2:.2f}")
    print(f"Support 3 (S3): {S3:.2f}")
