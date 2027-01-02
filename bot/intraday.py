"""Intraday (same-day, MIS) research: record 5-minute candles every day, and test intraday strategies
on them with Indian intraday costs. Nothing here trades the live paper account.

    python -m bot.lab intraday-record      # save every complete trading day Yahoo still has (~60 days of 5m bars)
    python -m bot.lab intraday-lab         # test the intraday strategies on everything recorded so far

Why record: free data only goes back ~60 days for 5-minute bars, far too little to judge a strategy.
Each day is saved once to state/data/intraday/5m/<YYYY-MM-DD>.csv.gz and never rewritten, so the
history grows by one day per trading day (~15 MB a year).

Rules of the intraday test (fixed before any result):
  * A strategy only sees bars up to the one it acts on; entry at the NEXT bar's open; forced exit 15:15.
  * ₹10,000 split equally across that day's trades (max 5), no leverage.
  * Costs per order: brokerage min(₹20, 0.03%), STT 0.025% on the sell side, exchange 0.00297%,
    SEBI 0.0001%, stamp duty 0.003% on the buy side, 18% GST on brokerage+exchange, and 0.03% slippage.
  * First half of the recorded days = design, second half = test. A strategy is only a candidate for the
    paper account after ≥ 250 recorded days AND the same bar as delivery: test-half t ≥ 2 after costs.
"""
import datetime as dt
import json

import numpy as np
import pandas as pd

from . import config

DIR = config.STATE_DIR / "data" / "intraday" / "5m"
OUT_MD = config.STATE_DIR / "intraday_report.md"
OUT_JSON = config.STATE_DIR / "intraday_results.json"
TICKERS = list(config.UNIVERSE) + ["NIFTYBEES", "BANKBEES", "JUNIORBEES", "GOLDBEES"]
INDEX = ["^NSEI", "^NSEBANK"]
MIN_DAYS_FOR_PROMOTION = 250
CAPITAL = 10_000.0
MAX_TRADES = 5
EXIT_TIME = dt.time(15, 15)
IST = "Asia/Kolkata"


# ------------------------------------------------------------------ recording
def _download(period="60d"):
    import yfinance as yf
    syms = [f"{t}.NS" for t in TICKERS] + INDEX
    raw = yf.download(syms, period=period, interval="5m", auto_adjust=False, progress=False,
                      group_by="ticker", threads=True, prepost=False)
    have = set(raw.columns.get_level_values(0)) if len(raw) else set()
    missing = [s for s in syms if s not in have or raw[s]["Close"].notna().sum() == 0]
    extra = {}
    for s in missing:          # yfinance's threaded download sometimes drops a ticker ("database is locked")
        try:
            one = yf.download(s, period=period, interval="5m", auto_adjust=False, progress=False, threads=False)
            if len(one):
                one.columns = one.columns.get_level_values(0) if isinstance(one.columns, pd.MultiIndex) else one.columns
                extra[s] = one
        except Exception as e:
            print(f"[intraday] {s}: {e}")
    frames = []
    for s in syms:
        if s in extra:
            d = extra[s].dropna(subset=["Open", "Close"]).copy()
        elif s in have:
            d = raw[s].dropna(subset=["Open", "Close"]).copy()
        else:
            continue
        if d.empty:
            continue
        idx = pd.to_datetime(d.index)
        idx = idx.tz_localize("UTC") if idx.tz is None else idx
        d.index = idx.tz_convert(IST).tz_localize(None)
        d["ticker"] = s.replace(".NS", "")
        frames.append(d[["ticker", "Open", "High", "Low", "Close", "Volume"]])
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames)
    df.index.name = "time"
    return df


def _last_complete_session(now):
    d = now.date() if now.time() >= dt.time(15, 35) else now.date() - dt.timedelta(days=1)
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def record(force=False):
    DIR.mkdir(parents=True, exist_ok=True)
    now = pd.Timestamp.now(tz=IST).tz_localize(None)
    want = _last_complete_session(now)
    if not force and (DIR / f"{want}.csv.gz").exists():
        print(f"[intraday] {want} already recorded; nothing to do")
        return 0
    df = _download()
    if df.empty:
        print("[intraday] Yahoo returned no 5-minute data")
        return 0
    saved = 0
    for day, g in df.groupby(df.index.date):
        f = DIR / f"{day}.csv.gz"
        if f.exists():
            continue
        # only complete sessions: today counts once the market has closed (15:30 IST)
        if day == now.date() and now.time() < dt.time(15, 35):
            continue
        if g.index.time.max() < dt.time(15, 0):
            continue
        g.round(3).to_csv(f, compression="gzip")
        saved += 1
    days = sorted(p.name[:10] for p in DIR.glob("*.csv.gz"))
    print(f"[intraday] saved {saved} new day(s); {len(days)} recorded"
          + (f" ({days[0]} → {days[-1]})" if days else ""))
    return saved


def load_days():
    files = sorted(DIR.glob("*.csv.gz"))
    out = {}
    for f in files:
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        out[f.name[:10]] = d
    return out


# ------------------------------------------------------------------ costs
def order_cost(value, side):
    brok = min(20.0, 0.0003 * value)
    exch = 0.0000297 * value
    fee = brok + exch + 0.000001 * value + 0.18 * (brok + exch) + 0.0003 * value
    if side == "SELL":
        fee += 0.00025 * value
    else:
        fee += 0.00003 * value
    return fee


def trade_pnl(entry, exit_, direction, budget):
    """Net ₹ P&L of one round trip with whole shares (direction +1 long, -1 short)."""
    n = int(budget // entry)
    if n <= 0:
        return None
    buy_px, sell_px = (entry, exit_) if direction > 0 else (exit_, entry)
    gross = n * (sell_px - buy_px)
    return gross - order_cost(n * buy_px, "BUY") - order_cost(n * sell_px, "SELL")


# ------------------------------------------------------------------ strategies
# Each takes one ticker's bars for one day (+ previous close) and returns a list of
# (entry_bar_position, direction, exit_rule) or simulates directly: here each returns
# (entry_price, exit_price, direction, strength) or None.
def _exit_idx(bars):
    t = bars.index.time
    k = np.where(t >= EXIT_TIME)[0]
    return k[0] if len(k) else len(bars) - 1


def s_orb(bars, prev_close, minutes=15):
    """Opening-range breakout: trade the first break of the first 15 minutes' high/low;
    stop at the other side of the range, else exit 15:15."""
    n = minutes // 5
    if len(bars) < n + 3:
        return None
    hi, lo = bars["High"].iloc[:n].max(), bars["Low"].iloc[:n].min()
    ex = _exit_idx(bars)
    for i in range(n, ex - 1):
        c = bars["Close"].iloc[i]
        if c > hi or c < lo:
            d = 1 if c > hi else -1
            entry = bars["Open"].iloc[i + 1]
            stop = lo if d > 0 else hi
            for j in range(i + 1, ex):
                if (d > 0 and bars["Low"].iloc[j] <= stop) or (d < 0 and bars["High"].iloc[j] >= stop):
                    return entry, stop, d, abs(c / (hi if d > 0 else lo) - 1)
            return entry, bars["Open"].iloc[ex], d, abs(c / (hi if d > 0 else lo) - 1)
    return None


def s_vwap_revert(bars, prev_close, dev=0.01):
    """After 10:30, buy a >1% drop below VWAP (short a >1% pop above); exit at VWAP or 15:15."""
    tp = (bars["High"] + bars["Low"] + bars["Close"]) / 3
    vw = (tp * bars["Volume"]).cumsum() / bars["Volume"].cumsum().replace(0, np.nan)
    ex = _exit_idx(bars)
    start = np.searchsorted(bars.index.time, dt.time(10, 30))
    for i in range(start, ex - 1):
        c, v = bars["Close"].iloc[i], vw.iloc[i]
        if not np.isfinite(v):
            continue
        x = c / v - 1
        if abs(x) > dev:
            d = -1 if x > 0 else 1
            entry = bars["Open"].iloc[i + 1]
            for j in range(i + 1, ex):
                if (d > 0 and bars["High"].iloc[j] >= vw.iloc[j]) or (d < 0 and bars["Low"].iloc[j] <= vw.iloc[j]):
                    return entry, vw.iloc[j], d, abs(x)
            return entry, bars["Open"].iloc[ex], d, abs(x)
    return None


def s_gap_fade(bars, prev_close, gap=0.01):
    """Open gaps >1% from yesterday's close: fade it after the first bar; target yesterday's close."""
    if prev_close is None or len(bars) < 4:
        return None
    g = bars["Open"].iloc[0] / prev_close - 1
    if abs(g) < gap:
        return None
    d = -1 if g > 0 else 1
    entry = bars["Open"].iloc[1]
    ex = _exit_idx(bars)
    for j in range(1, ex):
        if (d > 0 and bars["High"].iloc[j] >= prev_close) or (d < 0 and bars["Low"].iloc[j] <= prev_close):
            return entry, prev_close, d, abs(g)
    return entry, bars["Open"].iloc[ex], d, abs(g)


def s_gap_go(bars, prev_close, gap=0.01, minutes=15):
    """Gap >1% that holds its direction over the first 15 minutes: ride it to 15:15."""
    n = minutes // 5
    if prev_close is None or len(bars) < n + 2:
        return None
    g = bars["Open"].iloc[0] / prev_close - 1
    if abs(g) < gap:
        return None
    first = bars["Close"].iloc[n - 1] / bars["Open"].iloc[0] - 1
    if np.sign(first) != np.sign(g):
        return None
    d = 1 if g > 0 else -1
    ex = _exit_idx(bars)
    return bars["Open"].iloc[n], bars["Open"].iloc[ex], d, abs(g)


def s_first_half_hour(bars, prev_close):
    """Intraday momentum (Gao et al.): the first 30 minutes' direction, traded 14:45 → 15:15."""
    t = bars.index.time
    k30 = np.searchsorted(t, dt.time(9, 45))
    k_in = np.searchsorted(t, dt.time(14, 45))
    ex = _exit_idx(bars)
    if k30 < 1 or k_in >= ex or k30 >= len(bars):
        return None
    base = prev_close if prev_close else bars["Open"].iloc[0]
    r = bars["Close"].iloc[k30 - 1] / base - 1
    if abs(r) < 0.002:
        return None
    return bars["Open"].iloc[k_in], bars["Open"].iloc[ex], 1 if r > 0 else -1, abs(r)


def s_late_momentum(bars, prev_close):
    """Day's move so far at 14:00 continues into 15:15 (trend days)."""
    t = bars.index.time
    k = np.searchsorted(t, dt.time(14, 0))
    ex = _exit_idx(bars)
    if k < 2 or k >= ex:
        return None
    r = bars["Close"].iloc[k - 1] / bars["Open"].iloc[0] - 1
    if abs(r) < 0.01:
        return None
    return bars["Open"].iloc[k], bars["Open"].iloc[ex], 1 if r > 0 else -1, abs(r)


STRATS = {
    "Opening-range breakout (15 min)": (s_orb, "stocks"),
    "VWAP reversion (±1% after 10:30)": (s_vwap_revert, "stocks"),
    "Gap fade (>1% gap)": (s_gap_fade, "stocks"),
    "Gap and go (>1% gap that holds)": (s_gap_go, "stocks"),
    "Late-day momentum (≥1% by 14:00)": (s_late_momentum, "stocks"),
    "NIFTYBEES first-half-hour momentum": (s_first_half_hour, "NIFTYBEES"),
    "NIFTYBEES opening-range breakout": (s_orb, "NIFTYBEES"),
}


# ------------------------------------------------------------------ backtest
def daily_pnl(days: dict, fn, which):
    """₹ P&L per day for one strategy: up to MAX_TRADES signals (strongest first), ₹10k split equally."""
    prev_close = {}
    out = {}
    for day in sorted(days):
        d = days[day]
        sigs = []
        names = [which] if which != "stocks" else [t for t in config.UNIVERSE]
        for t in names:
            bars = d[d["ticker"] == t].sort_index()
            if len(bars) < 10:
                continue
            r = fn(bars, prev_close.get(t))
            if r:
                sigs.append((r[3], t, r))
        for t, bars in d.groupby("ticker"):
            prev_close[t] = bars.sort_index()["Close"].iloc[-1]
        sigs.sort(key=lambda x: -x[0])
        sigs = sigs[:MAX_TRADES]
        pnl = 0.0
        for _, t, (entry, exit_, direction, _) in sigs:
            p = trade_pnl(entry, exit_, direction, CAPITAL / max(len(sigs), 1))
            pnl += p or 0.0
        out[day] = (pnl, len(sigs))
    s = pd.DataFrame(out, index=["pnl", "trades"]).T
    s.index = pd.to_datetime(s.index)
    return s


def _stats(s):
    if len(s) < 5:
        return None
    r = s["pnl"] / CAPITAL
    active = s[s["trades"] > 0]
    sd = r.std()
    return dict(days=len(s), trades=int(s["trades"].sum()), total_pnl=float(s["pnl"].sum()),
                avg_day_pct=100 * float(r.mean()), t=float(r.mean() / sd * np.sqrt(len(r))) if sd > 0 else 0.0,
                win_days_pct=100 * float((active["pnl"] > 0).mean()) if len(active) else None,
                worst_day=float(s["pnl"].min()))


def lab():
    days = load_days()
    n = len(days)
    today = dt.date.today().isoformat()
    if n < 10:
        msg = f"# Intraday lab — {today}\n\nOnly {n} recorded day(s) so far; need at least 10 to test anything.\n"
        OUT_MD.write_text(msg)
        print(msg)
        return
    keys = sorted(days)
    half = keys[n // 2]
    rows = []
    for name, (fn, which) in STRATS.items():
        s = daily_pnl(days, fn, which)
        d, t = _stats(s.loc[:keys[n // 2 - 1]]), _stats(s.loc[half:])
        a = _stats(s)
        rows.append(dict(strategy=name, design=d, test=t, all=a))
        print(f"[intraday] {name}: ₹{a['total_pnl']:+,.0f} over {a['days']} days, {a['trades']} trades", flush=True)
    enough = n >= MIN_DAYS_FOR_PROMOTION
    cands = [r for r in rows if enough and r["design"] and r["design"]["t"] > 0 and r["test"] and r["test"]["t"] >= 2]
    f = lambda x, p=1: "n/a" if x is None else f"{x:+.{p}f}"
    L = [f"# Intraday lab — {today}", "",
         f"{n} recorded trading days ({keys[0]} → {keys[-1]}). Design = first half, test = second half. "
         "₹10,000 split across up to 5 trades a day, no leverage, Indian intraday costs (see `bot/intraday.py`).", "",
         ("**Verdict:** " + (", ".join(r["strategy"] for r in cands) + " passed the test half — can be proposed for paper trading."
                             if cands else
                             ("nothing passed." if enough else
                              f"too little history to decide anything — {n} of the {MIN_DAYS_FOR_PROMOTION} days needed. "
                              "Numbers below are for watching only."))), "",
         "| Strategy | Design: ₹ P&L · avg/day · t | Test: ₹ P&L · avg/day · t | Trades (all) | Winning days | Worst day |",
         "|---|---|---|---|---|---|"]
    for r in rows:
        d, t, a = r["design"], r["test"], r["all"]
        L.append(f"| {r['strategy']} | ₹{f(d and d['total_pnl'], 0)} · {f(d and d['avg_day_pct'], 2)}% · {f(d and d['t'], 2)} | "
                 f"₹{f(t and t['total_pnl'], 0)} · {f(t and t['avg_day_pct'], 2)}% · {f(t and t['t'], 2)} | "
                 f"{a['trades']} | {'n/a' if a['win_days_pct'] is None else round(a['win_days_pct'])}% | ₹{f(a['worst_day'], 0)} |")
    L += ["", "Intraday trading is where most retail traders lose money: SEBI's 2023 study found about 7 in 10 "
          "individual intraday traders lost money in FY2023. Costs and slippage matter more than the signal."]
    OUT_MD.write_text("\n".join(L) + "\n")
    OUT_JSON.write_text(json.dumps(dict(date=today, days=n, rows=rows, passed=[r["strategy"] for r in cands]),
                                   indent=1, default=float))
    print("\n".join(L))


if __name__ == "__main__":
    import sys
    (record if (sys.argv[1:] or ["lab"])[0] == "record" else lab)()
