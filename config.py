# config.py
import pandas as pd

# ---- Dynamic Universe Loader ----
def load_universe(limit=200):
    """
    Fetch top NSE stocks by traded volume dynamically.
    Uses official NSE Bhavcopy CSV.
    """
    try:
        url = "https://archives.nseindia.com/products/content/sec_bhavdata_full.csv"
        df = pd.read_csv(url)
        df = df.sort_values(by="TOTTRDQTY", ascending=False)
        symbols = df["SYMBOL"].tolist()
        return [s + ".NS" for s in symbols[:limit]]
    except Exception as e:
        print("⚠ NSE URL failed, fallback to NIFTY-50:", e)
        # fallback static list (safety)
        return [
            "RELIANCE.NS","TCS.NS","INFY.NS","ICICIBANK.NS","HDFCBANK.NS",
            "SBIN.NS","LT.NS","AXISBANK.NS","MARUTI.NS","BHARTIARTL.NS"
        ]


# ---- Universe Output ----
UNIVERSE = load_universe(limit=200)  # CHANGE SIZE IF YOU WANT

# ---- Data Settings ----
LOOKBACK_DAYS = 120
ATR_PERIOD = 14
RS_LOOKBACK = 20

# ---- Risk Settings ----
RR_TARGET = 2.0
ATR_BUFFER_MULT = 0.5

# ---- Filters ----
MIN_AVG_VOLUME = 100_000
MAX_CANDIDATES = 25
