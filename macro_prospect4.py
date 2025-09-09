import feedparser
from textblob import TextBlob
import pandas as pd
from datetime import datetime
from fredapi import Fred

# ---------------------------
# 1. Konfigurasi FRED (Makro Ekonomi)
# ---------------------------
fred = Fred(api_key='ccc3eb9171de455046b78b76990927d7')

macro_series = {
    'GDP_Growth': 'A191RO1Q156NBEA',
    'Inflation': 'CPIAUCSL',
    'Interest_Rate': 'FEDFUNDS',
    'Gov_Spending': 'FGEXPND',
    'Trade_Balance': 'NETEXP'
}

macro_data = {}
for name, series_id in macro_series.items():
    macro_data[name] = fred.get_series(series_id)

df_macro = pd.concat(macro_data, axis=1)
df_macro.columns = list(macro_series.keys())
df_macro['Year'] = df_macro.index.year
df_macro = df_macro.groupby('Year').last().reset_index()
df_macro['Gov_Spending_Growth'] = df_macro['Gov_Spending'].pct_change() * 100

# ---------------------------
# 2. RSS feed multi-sumber
# ---------------------------
rss_urls = [
    'https://www.cnbc.com/id/100003114/device/rss/rss.html',
    'https://finance.yahoo.com/rss/topstories',
    'https://www.investing.com/rss/news.rss',
    'https://www.reuters.com/finance'
]

# ---------------------------
# 3. Kata kunci sektor lebih lengkap
# ---------------------------
sectors_keywords = {
    'Consumer Goods': ['retail', 'consumer', 'food', 'beverage', 'supermarket'],
    'Industrials': ['infrastructure', 'construction', 'factory', 'machinery', 'manufacturing'],
    'Financials': ['bank', 'finance', 'interest rate', 'loan', 'credit', 'investment'],
    'Technology': ['tech', 'software', 'hardware', 'semiconductor', 'AI', 'cloud'],
    'Energy': ['oil', 'gas', 'energy', 'coal', 'renewable'],
    'Exporters': ['export', 'trade balance', 'shipping', 'import', 'logistics']
}

# ---------------------------
# 4. Ambil berita & analisis sentimen (NLP)
# ---------------------------
today = datetime.today()
current_month = today.month
current_year = today.year

sector_scores_news = {sec: 0 for sec in sectors_keywords.keys()}

for url in rss_urls:
    feed = feedparser.parse(url)
    for entry in feed.entries:
        published = entry.get('published_parsed')
        if published and (published.tm_year == current_year and published.tm_mon == current_month):
            text = (entry.title + ' ' + entry.get('summary', '')).lower()
            polarity = TextBlob(text).sentiment.polarity
            for sector, keywords in sectors_keywords.items():
                if any(k in text for k in keywords):
                    if polarity > 0:
                        sector_scores_news[sector] += 1
                    elif polarity < 0:
                        sector_scores_news[sector] -= 1
                    else:
                        sector_scores_news[sector] += 0.5  # netral

# ---------------------------
# 5. Integrasi makro ekonomi → skor sektor
# ---------------------------
# Ambil data makro terakhir
latest_macro = df_macro.iloc[-1]

def sector_score_macro(sector):
    score = 0
    if sector in ['Consumer Goods', 'Technology']:
        score += 1 if latest_macro['GDP_Growth'] > 2 else 0
    if sector == 'Consumer Goods':
        score += 1 if latest_macro['Inflation'] < 5 else 0
    if sector == 'Industrials':
        score += 1 if latest_macro['Gov_Spending_Growth'] > 2 else 0
    if sector == 'Financials':
        score += 1 if latest_macro['Interest_Rate'] > 1 else 0
    if sector in ['Energy', 'Exporters']:
        score += 1 if latest_macro['Trade_Balance'] > 0 else 0
    return score

# ---------------------------
# 6. Hitung skor total & prediksi prospek
# ---------------------------
final_sectors = []
for sector in sectors_keywords.keys():
    total_score = sector_scores_news[sector] + sector_score_macro(sector)
    if total_score >= 3:
        prospect = 'High'
    elif total_score >= 1.5:
        prospect = 'Medium'
    else:
        prospect = 'Low'
    final_sectors.append({
        'Year': current_year,
        'Month': current_month,
        'Sector': sector,
        'News_Score': sector_scores_news[sector],
        'Macro_Score': sector_score_macro(sector),
        'Total_Score': total_score,
        'Prospect': prospect
    })

df_final = pd.DataFrame(final_sectors)
df_final.to_excel('Sector_Prospect_Macro_News.xlsx', index=False)
print(df_final)
