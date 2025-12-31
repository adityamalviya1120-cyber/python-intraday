import pandas as pd
import numpy as np
import yfinance as yf

from config import (
    UNIVERSE, LOOKBACK_DAYS, ATR_PERIOD, RS_LOOKBACK,
    RR_TARGET, ATR_BUFFER_MULT, MIN_AVG_VOLUME, MAX_CANDIDATES
)

INDEX_TICKER = "^NSEI"

def fetch_history(ticker: str, period_days: int = LOOKBACK_DAYS) -> pd.DataFrame:
    try:
        df = yf.download(ticker, period=f"{period_days}d", interval="1d", auto_adjust=False, progress=False)
        if df is None or df.empty:
            return pd.DataFrame()
        return df.rename(columns=str.lower).dropna()
    except:
        return pd.DataFrame()

def compute_atr(df: pd.DataFrame, period: int = ATR_PERIOD) -> pd.Series:
    high, low, close = df["high"], df["low"], df["close"]
    prev_close = close.shift(1)
    tr = pd.concat([
        (high - low),
        (high - prev_close).abs(),
        (low - prev_close).abs()
    ], axis=1).max(axis=1)
    return tr.rolling(period).mean()

def relative_strength(stock_df, index_df, lookback=RS_LOOKBACK) -> float:
    if len(stock_df) < lookback or len(index_df) < lookback:
        return np.nan
    try:
        s_last = float(stock_df["close"].iloc[-1])
        s_past = float(stock_df["close"].iloc[-lookback])
        i_last = float(index_df["close"].iloc[-1])
        i_past = float(index_df["close"].iloc[-lookback])
        return float((s_last/s_past - 1) - (i_last/i_past - 1))
    except:
        return np.nan

def liquidity_filter(df):
    if df.empty or "volume" not in df.columns:
        return False
    avg_val = float(df["volume"].tail(20).mean())
    return avg_val >= MIN_AVG_VOLUME

def breakout_readiness(df):
    if len(df) < 20:
        return 0.0
    recent = df.tail(20)
    range_pct = (recent["high"].max() - recent["low"].min()) / recent["close"].iloc[-1]
    close_pos = (recent["close"].iloc[-1] - recent["low"].min()) / (recent["high"].max() - recent["low"].min() + 1e-9)
    vol_ratio = float(recent["volume"].iloc[-1] / recent["volume"].rolling(20).mean().iloc[-1])
    score = (1/(range_pct+1e-6))*0.4 + close_pos*0.3 + min(vol_ratio,3.0)*0.3
    return float(score)

def plan_levels(df, atr):
    if len(df) < 2 or atr.empty or pd.isna(atr.iloc[-1]):
        return {}
    prev, last = df.iloc[-2], df.iloc[-1]
    atr_val = float(atr.iloc[-1])
    entry = float(prev["high"])
    struct_sl = float(prev["low"])
    sl = struct_sl - ATR_BUFFER_MULT * atr_val
    target = entry + RR_TARGET * (entry - sl)
    return {
        "buy_price": round(entry,2),
        "stop_loss": round(sl,2),
        "target": round(target,2),
        "atr": round(atr_val,2),
        "prev_close": round(last["close"],2),
        "prev_high": round(prev["high"],2),
        "prev_low": round(prev["low"],2)
    }

def shortlist_candidates():
    index_df = fetch_history(INDEX_TICKER, LOOKBACK_DAYS)
    results = []

    for symbol in UNIVERSE:
        df = fetch_history(symbol)
        if df.empty:
            continue

        atr = compute_atr(df)
        if pd.isna(atr.iloc[-1]):
            continue

        if not liquidity_filter(df):   # now looser filter
            continue

        rs = relative_strength(df, index_df)
        br = breakout_readiness(df)

        composite = float(0.7*br + 0.3*(rs if not pd.isna(rs) else 0.0))

        plan = plan_levels(df, atr)
        if plan:
            results.append({
                "ticker": symbol,
                "score": round(composite,3),
                "rs_excess": round(rs,3) if not pd.isna(rs) else None,
                **plan
            })

    ranked = sorted(results, key=lambda x:x["score"], reverse=True)
    return ranked[:MAX_CANDIDATES]
