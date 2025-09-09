import feedparser
from textblob import TextBlob
import pandas as pd
from datetime import datetime

# ---------------------------
# 1. RSS feed
# ---------------------------
rss_urls = [
    'https://www.cnbc.com/id/100003114/device/rss/rss.html',
    'https://finance.yahoo.com/rss/topstories'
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
# 3. Ambil berita bulan ini
# ---------------------------
today = datetime.today()
current_month = today.month
current_year = today.year

sector_scores = {sec: 0 for sec in sectors_keywords.keys()}

for url in rss_urls:
    feed = feedparser.parse(url)
    for entry in feed.entries:
        # ambil tanggal publikasi
        published = entry.get('published_parsed')  # struct_time
        if published and (published.tm_year == current_year and published.tm_mon == current_month):
            text = (entry.title + ' ' + entry.get('summary', '')).lower()
            polarity = TextBlob(text).sentiment.polarity
            for sector, keywords in sectors_keywords.items():
                if any(k in text for k in keywords):
                    if polarity > 0:
                        sector_scores[sector] += 1
                    elif polarity < 0:
                        sector_scores[sector] -= 1
                    else:
                        sector_scores[sector] += 0.5  # netral beri skor ringan

# ---------------------------
# 4. Buat tabel per bulan
# ---------------------------
df_sector_month = pd.DataFrame([
    {'Month': current_month, 'Year': current_year, 'Sector': sec, 'Score': score,
     'Prospect': 'High' if score >= 2 else 'Medium' if score >= 1 else 'Low'}
    for sec, score in sector_scores.items()
])

print(df_sector_month)
df_sector_month.to_excel('Sector_News_Prospects_Monthly.xlsx', index=False)
