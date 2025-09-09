import feedparser
from textblob import TextBlob
import pandas as pd
from datetime import datetime
from fredapi import Fred

# ---------------------------
# 1. Konfigurasi FRED
# ---------------------------
fred = Fred(api_key='ccc3eb9171de455046b78b76990927d7')

macro_series = {
    'GDP_Growth': 'A191RO1Q156NBEA',      # GDP tahunan/kuartal terakhir bisa dijadikan tahunan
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
df_macro['Date'] = df_macro.index
df_macro['Year'] = df_macro['Date'].dt.year
df_macro['Gov_Spending_Growth'] = df_macro['Gov_Spending'].pct_change() * 100

# Ambil data **per tahun terakhir**
df_macro_y = df_macro.groupby('Year').last().reset_index()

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
# 3. Kata kunci sektor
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
# 4. Ambil berita & analisis sentimen per tahun
# ---------------------------
sector_scores_news = {}

for url in rss_urls:
    feed = feedparser.parse(url)
    for entry in feed.entries:
        published = entry.get('published_parsed')
        if published:
            year = published.tm_year
            if year not in sector_scores_news:
                sector_scores_news[year] = {sec:0 for sec in sectors_keywords.keys()}
            text = (entry.title + ' ' + entry.get('summary','')).lower()
            polarity = TextBlob(text).sentiment.polarity
            for sector, keywords in sectors_keywords.items():
                if any(k in text for k in keywords):
                    if polarity > 0:
                        sector_scores_news[year][sector] += 1
                    elif polarity < 0:
                        sector_scores_news[year][sector] -= 1
                    else:
                        sector_scores_news[year][sector] += 0.5

# ---------------------------
# 5. Fungsi skor makro per sektor
# ---------------------------
def sector_score_macro(row, sector):
    score = 0
    if sector in ['Consumer Goods','Technology']:
        score += 1 if row['GDP_Growth'] > 2 else 0
    if sector == 'Consumer Goods':
        score += 1 if row['Inflation'] < 5 else 0
    if sector == 'Industrials':
        score += 1 if row['Gov_Spending_Growth'] > 2 else 0
    if sector == 'Financials':
        score += 1 if row['Interest_Rate'] > 1 else 0
    if sector in ['Energy','Exporters']:
        score += 1 if row['Trade_Balance'] > 0 else 0
    return score

# ---------------------------
# 6. Hitung skor total & prospek tahunan
# ---------------------------
final_list = []

for _, row in df_macro_y.iterrows():
    year = row['Year']
    news_scores = sector_scores_news.get(year, {sec:0 for sec in sectors_keywords.keys()})
    for sector in sectors_keywords.keys():
        macro_score = sector_score_macro(row, sector)
        news_score = news_scores.get(sector,0)
        total_score = macro_score + news_score
        if total_score >= 3:
            prospect = 'High'
        elif total_score >= 1.5:
            prospect = 'Medium'
        else:
            prospect = 'Low'
        final_list.append({
            'Year': year,
            'Sector': sector,
            'News_Score': news_score,
            'Macro_Score': macro_score,
            'Total_Score': total_score,
            'Prospect': prospect
        })

df_final = pd.DataFrame(final_list)

# ---------------------------
# 7. Simpan hasil Excel per tahun
# ---------------------------
df_final.to_excel('Sector_Prospect_Macro_News_Yearly.xlsx', index=False)
print(df_final)
