import feedparser
from textblob import TextBlob
import pandas as pd

# ---------------------------
# 1. RSS feed aktif
# ---------------------------
rss_urls = [
    'https://www.cnbc.com/id/100003114/device/rss/rss.html',  # CNBC Finance
    'https://finance.yahoo.com/rss/topstories'                # Yahoo Finance
]

# ---------------------------
# 2. Kata kunci per sektor
# ---------------------------
sectors_keywords = {
    'Consumer Goods': ['retail', 'consumer', 'food', 'beverage', 'supermarket'],
    'Industrials': ['infrastructure', 'construction', 'factory', 'machinery', 'manufacturing'],
    'Financials': ['bank', 'finance', 'interest rate', 'loan', 'credit'],
    'Technology': ['tech', 'software', 'hardware', 'semiconductor', 'AI'],
    'Energy': ['oil', 'gas', 'energy', 'coal', 'renewable'],
    'Exporters': ['export', 'trade balance', 'shipping', 'import']
}

# ---------------------------
# 3. Ambil berita & analisis sentimen
# ---------------------------
sector_scores = {sec: 0 for sec in sectors_keywords.keys()}

for url in rss_urls:
    feed = feedparser.parse(url)
    for entry in feed.entries:
        text = (entry.title + ' ' + entry.get('summary', '')).lower()
        polarity = TextBlob(text).sentiment.polarity
        for sector, keywords in sectors_keywords.items():
            if any(k in text for k in keywords):
                if polarity > 0:
                    sector_scores[sector] += 1
                elif polarity < 0:
                    sector_scores[sector] -= 1
                else:
                    sector_scores[sector] += 0.5  # netral tetap beri skor ringan

# ---------------------------
# 4. Buat tabel hasil
# ---------------------------
df_sector_news = pd.DataFrame([
    {'Sector': sec, 'Score': score,
     'Prospect': 'High' if score >= 2 else 'Medium' if score >= 1 else 'Low'}
    for sec, score in sector_scores.items()
])

# Tampilkan & simpan
print(df_sector_news)
df_sector_news.to_excel('Sector_News_Prospects_Fixed.xlsx', index=False)
