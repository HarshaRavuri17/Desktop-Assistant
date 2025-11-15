# backend/news_finance.py
"""
Fetch market index values and top business headlines.

Dependencies:
  pip install yfinance feedparser
"""

from datetime import datetime
import yfinance as yf
import feedparser

# Map friendly names -> Yahoo Finance tickers
TICKERS = {
    "Sensex": "^BSESN",         # S&P BSE SENSEX
    "Nifty50": "^NSEI",         # NIFTY 50
    "Bankex": "BSE-BANK.BO",    # S&P BSE BANKEX
    "FinNifty": "^CNXFIN",      # NIFTY FIN SERVICE (approximate)
    "DowJones": "^DJI"          # Dow Jones Industrial Average
}

# Google News RSS query for business headlines (India-focused)
NEWS_RSS_URL = "https://news.google.com/rss/search?q=business+news&hl=en-IN&gl=IN&ceid=IN:en"


def _fetch_ticker_quote(ticker):
    """
    Returns dict {'value': '12345.67', 'change': '+0.12%'} or None on failure.
    """
    try:
        t = yf.Ticker(ticker)
        info = {}
        # Try fast attributes first
        price = None
        prev = None
        try:
            info = t.info or {}
        except Exception:
            info = {}
        price = info.get("regularMarketPrice") or info.get("previousClose")
        prev = info.get("previousClose")

        # Fallback to history if price not available
        if price is None:
            try:
                hist = t.history(period="1d", interval="1m")
                if not hist.empty:
                    price = float(hist["Close"].iloc[-1])
                    prev = float(hist["Close"].iloc[0]) if len(hist) > 1 else price
            except Exception:
                pass

        if price is None:
            return None

        try:
            change_pct = ((price - prev) / prev) * 100 if prev and prev != 0 else 0.0
        except Exception:
            change_pct = 0.0

        sign = "+" if change_pct >= 0 else ""
        return {"value": f"{price:,.2f}", "change": f"{sign}{change_pct:.2f}%"}
    except Exception:
        return None


def get_market_data():
    """
    Return a dictionary:
    {
      "indices": { "Sensex": {"value":"72,180.15","change":"+0.54%"}, ... },
      "news": ["headline1", "headline2", ...],
      "timestamp": "2025-10-20T12:34:56"
    }
    """
    result = {"indices": {}, "news": [], "timestamp": datetime.utcnow()}

    # Fetch indices
    for name, tk in TICKERS.items():
        q = _fetch_ticker_quote(tk)
        if q:
            result["indices"][name] = q
        else:
            result["indices"][name] = {"value": "N/A", "change": "N/A"}

    # Fetch news headlines (top 5)
    try:
        feed = feedparser.parse(NEWS_RSS_URL)
        headlines = []
        for entry in (feed.entries or [])[:8]:
            title = entry.get("title")
            if title:
                headlines.append(title)
        result["news"] = headlines[:5]
    except Exception:
        result["news"] = []

    result["timestamp"] = datetime.utcnow().isoformat()
    return result
