"""Live ETF-mix strategy: hold config.ETF_MIX, re-balance quarterly with a drift band.
Same rules as the tested version in bot/strategy_lab.simulate (see state/strategy_research.md)."""
import math

import numpy as np
import pandas as pd

from . import config


def despike(df: pd.DataFrame) -> pd.DataFrame:
    """Remove 1–3 day bad ticks (e.g. a 10× drop that reverses) that Yahoo shows around ETF splits."""
    df = df.copy()
    for c in df.columns:
        s = df[c]
        ref = s.rolling(9, center=True, min_periods=3).median()
        bad = ((s / ref) > 2.5) | ((s / ref) < 0.4)
        df.loc[bad, c] = np.nan
        df[c] = df[c].ffill(limit=5)
    return df


def load_prices(period="2y") -> pd.DataFrame:
    import os
    tickers = list(config.ETF_MIX)
    if os.environ.get("BOT_SYNTHETIC") == "1":
        rng = np.random.default_rng(5)
        idx = pd.bdate_range(end=pd.Timestamp(os.environ.get("BOT_TODAY", pd.Timestamp.today().normalize())), periods=500)
        lv = {"NIFTYBEES": 280, "JUNIORBEES": 760, "GOLDBEES": 100, "MON100": 270}
        return pd.DataFrame({t: lv.get(t, 100) * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(idx))))
                             for t in tickers}, index=idx)
    import yfinance as yf
    raw = yf.download([f"{t}.NS" for t in tickers], period=period, interval="1d", auto_adjust=True,
                      progress=False, group_by="column", threads=True)["Close"]
    raw.index = pd.to_datetime(raw.index).tz_localize(None).normalize()
    raw.columns = [c.replace(".NS", "") for c in raw.columns]
    return despike(raw.ffill(limit=3))


def is_due(pf, date) -> bool:
    if pf.last_rebalance is None:
        return True
    if any(t not in config.ETF_MIX for t in pf.positions):      # still holding old stock picks
        return True
    return (pd.Timestamp(date) - pd.Timestamp(pf.last_rebalance)).days >= config.ETF_REBALANCE_DAYS


def rebalance(pf, prices: pd.Series, date) -> list:
    """Move the account to ETF_MIX. Returns the new trades."""
    n0 = len(pf.trades)
    w = {t: x for t, x in config.ETF_MIX.items() if pd.notna(prices.get(t))}
    total = pf.value(prices)
    want = {t: int(total * x / prices[t]) for t, x in w.items()}
    band, mt = config.ETF_DRIFT_BAND, config.ETF_MIN_TRADE
    for t in list(pf.positions):
        px = prices.get(t)
        if px is None or (isinstance(px, float) and math.isnan(px)):
            continue
        have, tgt = pf.positions[t]["shares"], want.get(t, 0)
        if tgt == 0:
            pf._sell(t, have, float(px), date, "switch to ETF mix" if t not in config.ETF_MIX else "rebalance")
        elif have > tgt and (have - tgt) / have > band and (have - tgt) * px > mt * total:
            pf._sell(t, have - tgt, float(px), date, "rebalance (trim)")
    for t in sorted(want, key=lambda t: -w[t]):
        have, tgt = pf.positions.get(t, {}).get("shares", 0), want[t]
        if tgt > have and (have == 0 or (tgt - have) / have > band) and (tgt - have) * prices[t] > mt * total:
            pf._buy(t, tgt - have, float(prices[t]), date, "ETF mix target" if have == 0 else "rebalance (top-up)")
    pf.last_rebalance = str(pd.Timestamp(date).date())
    return pf.trades[n0:]


def next_review(pf) -> pd.Timestamp | None:
    if not pf.last_rebalance:
        return None
    return pd.Timestamp(pf.last_rebalance) + pd.Timedelta(days=config.ETF_REBALANCE_DAYS)
