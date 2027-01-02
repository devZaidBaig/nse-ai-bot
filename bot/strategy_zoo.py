"""Strategy zoo: a wide catalogue of DELIVERY (multi-day) strategies, judged against the live ETF mix
under one fixed protocol, so a lucky backtest can't sneak into the live paper account.

    python -m bot.strategy_zoo            # needs state/data/prices/*.csv and state/data/gdelt/*.csv
    python -m bot.lab zoo                 # same, on GitHub Actions

Protocol (fixed BEFORE looking at any result — see state/zoo_report.md):
  * Same simulator as bot/strategy_lab.simulate: ₹10,000, whole shares, the bot's Indian cost model,
    signals from the previous close, fills at today's close, idle cash earns ~5.5%/yr.
  * Benchmark = the live ETF mix (50% NIFTYBEES / 20% JUNIORBEES / 15% GOLDBEES / 15% MON100, quarterly).
  * DESIGN period: everything up to 2022-12-31. Strategies are ranked ONLY on design-period
    information ratio (daily excess return vs the ETF mix, annualised).
  * The top 5 by design IR (design IR > 0) go to the HOLDOUT, 2023-01-01 → latest, once.
  * Promotion rule (chosen by Zaid, 2 Jan 2027): holdout excess return > 0 AND t-stat of daily
    excess return ≥ 2 AND worst drawdown no more than 10 points deeper than the ETF mix's.
    Everything else is reported, never promoted.
  * Stock strategies use today's NIFTY 50 list (survivorship bias flatters them) and start in 2020.
"""
import json
import math
import sys

import numpy as np
import pandas as pd

from . import config
from .strategy_lab import CASH_YIELD, load, simulate, etf_dual_momentum, stock_factor, \
    sc_lowvol, sc_mom, sc_lowvol_mom, sc_reversal, blend

DESIGN_END = "2022-12-31"
HOLDOUT_START = "2023-01-01"
ETF_START = "2013-01-01"
STOCK_START = "2020-01-01"
TOP_K = 5
T_MIN = 2.0
DD_SLACK = 10.0
MIX = dict(config.ETF_MIX)
CORE4 = ("NIFTYBEES", "JUNIORBEES", "GOLDBEES", "MON100")
OUT_MD = config.STATE_DIR / "zoo_report.md"
OUT_JSON = config.STATE_DIR / "zoo_results.json"


# ------------------------------------------------------------------ data helpers
def load_macro():
    m = pd.read_csv(config.STATE_DIR / "data" / "prices" / "macro_close.csv", index_col=0, parse_dates=True)
    return m.rename(columns={v: k for k, v in config.MACRO.items()})


def load_world_news(index):
    """Daily GDELT tone for the world/India topics (W_*.csv), aligned to trading days (2018→)."""
    from . import gdelt
    keys = [p.stem for p in gdelt.CACHE.glob("W_*.csv")]
    out = {}
    for k in keys:
        d = pd.read_csv(gdelt.CACHE / f"{k}.csv", index_col=0, parse_dates=True)
        out[k] = d["tone"].resample("D").mean()
    if not out:
        return pd.DataFrame(index=index)
    T = pd.DataFrame(out).sort_index()
    return T.reindex(T.index.union(index)).ffill(limit=5).reindex(index)


def load_company_news(index):
    from . import gdelt
    out = {}
    for t in config.UNIVERSE:
        f = gdelt.CACHE / f"{t.replace('&', 'and')}.csv"
        if f.exists():
            d = pd.read_csv(f, index_col=0, parse_dates=True)
            out[t] = d["tone"].resample("D").mean()
    T = pd.DataFrame(out).sort_index()
    return T.reindex(T.index.union(index)).ffill(limit=5).reindex(index)


def _rsi(s, n):
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def _lookup(frame):
    """Return fn(d) that reads a precomputed signal row at date d (or the last row before it)."""
    def get(d):
        try:
            return frame.loc[:d].iloc[-1]
        except IndexError:
            return None
    return get


# ------------------------------------------------------------------ ETF strategy builders
def static(w):
    return lambda d: dict(w)


def inverse_vol(ex, assets=CORE4, lb=63):
    vol = ex[list(assets)].pct_change(fill_method=None).rolling(lb).std()
    g = _lookup(vol)

    def fn(d):
        v = g(d)
        if v is None or v.isna().any():
            return dict(MIX)
        w = 1 / v
        return (w / w.sum()).to_dict()
    return fn


def vol_target(ex, base=MIX, target=0.10, lb=63, cap=1.0):
    r = sum(ex[t].pct_change(fill_method=None).fillna(0) * w for t, w in base.items())
    vol = r.rolling(lb).std() * np.sqrt(252)

    def fn(d):
        v = vol.loc[:d].iloc[-1] if len(vol.loc[:d]) else np.nan
        k = 1.0 if not np.isfinite(v) or v <= 0 else min(cap, target / v)
        return {t: w * k for t, w in base.items()}
    return fn


def trend_filtered(ex, base=MIX, sma=200):
    """Each ETF in the mix is held only while above its own `sma`-day average; its slice otherwise sits in cash."""
    above = ex[list(base)] > ex[list(base)].rolling(sma).mean()
    g = _lookup(above)

    def fn(d):
        a = g(d)
        return {t: w for t, w in base.items() if a is None or bool(a[t])}
    return fn


def ma_cross(ex, t="NIFTYBEES", idx="^NSEI", fast=50, slow=200, rest=None):
    s = ex[idx]
    on = s.rolling(fast).mean() > s.rolling(slow).mean()
    g = _lookup(on)

    def fn(d):
        o = g(d)
        return {t: 1.0} if o is None or bool(o) else (dict(rest) if rest else {})
    return fn


def donchian(ex, t="NIFTYBEES", idx="^NSEI", entry=55, exit_=20):
    s = ex[idx].dropna()
    hi, lo = s.rolling(entry).max().shift(1), s.rolling(exit_).min().shift(1)
    state, st = [], False
    for v, h, l in zip(s.values, hi.values, lo.values):
        if not st and np.isfinite(h) and v > h:
            st = True
        elif st and np.isfinite(l) and v < l:
            st = False
        state.append(st)
    g = _lookup(pd.Series(state, index=s.index))
    return lambda d: {t: 1.0} if bool(g(d)) else {}


def tsmom(ex, assets=CORE4, lb=252, base=MIX):
    """Time-series momentum: keep each asset's mix weight only if its own 12-month return beats cash."""
    r = ex[list(assets)] / ex[list(assets)].shift(lb) - 1
    g = _lookup(r)
    hurdle = CASH_YIELD * lb / 252

    def fn(d):
        x = g(d)
        return {t: base[t] for t in assets if x is None or not np.isfinite(x[t]) or x[t] > hurdle}
    return fn


def rsi2_dip(ex, t="NIFTYBEES", idx="^NSEI", buy=10, sell=70, sma=200, rest=None):
    """Connors-style: buy NIFTY after a sharp 2-day dip in an uptrend, sell on the bounce."""
    s = ex[idx].dropna()
    r = _rsi(s, 2)
    up = s > s.rolling(sma).mean()
    state, st = [], False
    for rv, u in zip(r.values, up.values):
        if not st and u and rv < buy:
            st = True
        elif st and (rv > sell or not u):
            st = False
        state.append(st)
    g = _lookup(pd.Series(state, index=s.index))
    return lambda d: {t: 1.0} if bool(g(d)) else (dict(rest) if rest else {})


def bollinger_dip(ex, t="NIFTYBEES", idx="^NSEI", n=20, k=2.0):
    s = ex[idx].dropna()
    m, sd = s.rolling(n).mean(), s.rolling(n).std()
    state, st = [], False
    for v, mm, ss in zip(s.values, m.values, sd.values):
        if not st and np.isfinite(ss) and v < mm - k * ss:
            st = True
        elif st and v > mm:
            st = False
        state.append(st)
    g = _lookup(pd.Series(state, index=s.index))
    return lambda d: {t: 1.0} if bool(g(d)) else {}


def turn_of_month(ex, t="NIFTYBEES", before=3, after=3, rest=None):
    idx = ex.index
    month = idx.to_period("M")
    pos = pd.Series(np.arange(len(idx)), index=idx)
    first = pos.groupby(month).transform("min")
    last = pos.groupby(month).transform("max")
    # signal for day d+1 is decided on d; hold if d+1 is within the window
    nxt_in = pd.Series(False, index=idx)
    k = pos.values
    inwin = ((k - first.values) < after) | ((last.values - k) < before)
    nxt_in.iloc[:-1] = inwin[1:]
    g = _lookup(nxt_in)
    return lambda d: {t: 1.0} if bool(g(d)) else (dict(rest) if rest else {})


def sell_in_may(ex, base=MIX, off=None):
    off = off or {"GOLDBEES": 0.5}

    def fn(d):
        nd = d + pd.Timedelta(days=1)
        return dict(off) if 5 <= nd.month <= 10 else dict(base)
    return fn


def regime(ex, signal: pd.Series, base=MIX, risk_off=None):
    """Hold `base` normally; when signal(prev day) is True, hold `risk_off` instead."""
    risk_off = risk_off if risk_off is not None else {"GOLDBEES": 0.3}
    g = _lookup(signal.astype(bool))

    def fn(d):
        s = g(d)
        return dict(risk_off) if (s is not None and bool(s)) else dict(base)
    return fn


def sector_rotation(ex, assets=("NIFTYBEES", "JUNIORBEES", "BANKBEES", "PSUBNKBEES", "INFRABEES", "GOLDBEES", "MON100"),
                    top=2, lb=126):
    return etf_dual_momentum(ex, assets, top=top, lookbacks=(lb,))


# ------------------------------------------------------------------ stock strategies (NIFTY 50)
def sc_52w_high(d, st, rets, vol):
    i = st.index.get_loc(d)
    return st.iloc[i] / st.iloc[max(0, i - 252):i + 1].max()


def sc_news_tone(tone):
    """Stocks whose 21-day news tone improved most vs their own 1-year norm (GDELT)."""
    z = (tone.rolling(21, min_periods=10).mean() - tone.rolling(252, min_periods=120).mean()) / \
        tone.rolling(252, min_periods=120).std()

    def sc(d, st, rets, vol):
        row = z.loc[:d]
        return row.iloc[-1] if len(row) else pd.Series(dtype=float)
    return sc


# ------------------------------------------------------------------ walk-forward ML allocator
def ml_allocator(ex, macro, news=None, assets=CORE4, horizon=21, top=2, retrain=63, min_train_years=3):
    """Gradient-boosted model, refit every quarter on PAST data only, predicts which ETF beats the
    others over the next month from price, macro and (optionally) world-news features. Holds the top 2."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    px = ex[list(assets)]
    feats = {}
    for t in assets:
        s = px[t]
        f = pd.DataFrame({
            "r21": s / s.shift(21) - 1, "r63": s / s.shift(63) - 1, "r126": s / s.shift(126) - 1,
            "r252": s / s.shift(252) - 1, "vol63": s.pct_change(fill_method=None).rolling(63).std(),
            "sma200": s / s.rolling(200).mean() - 1,
        })
        f["asset"] = assets.index(t)
        feats[t] = f
    glob = pd.DataFrame(index=ex.index)
    glob["vix"] = ex["^INDIAVIX"]
    glob["vix_z"] = (ex["^INDIAVIX"] - ex["^INDIAVIX"].rolling(252).mean()) / ex["^INDIAVIX"].rolling(252).std()
    m = macro.reindex(ex.index).ffill(limit=5)
    for c in ("usdinr", "brent", "spx", "gold", "dxy"):
        if c in m:
            glob[f"{c}_63"] = m[c] / m[c].shift(63) - 1
    if "us10y" in m:
        glob["us10y_d63"] = m["us10y"] - m["us10y"].shift(63)
    if news is not None and len(news.columns):
        nz = (news.rolling(21, min_periods=10).mean() - news.rolling(252, min_periods=120).mean()) / \
            news.rolling(252, min_periods=120).std()
        for c in nz.columns:
            glob[f"news_{c}"] = nz[c]
    fwd = px.shift(-horizon) / px - 1
    rel = fwd.sub(fwd.mean(axis=1), axis=0)
    rows = []
    for t in assets:
        f = feats[t].join(glob)
        f["y"] = rel[t]
        f["ticker"] = t
        rows.append(f)
    panel = pd.concat(rows).sort_index()
    X_cols = [c for c in panel.columns if c not in ("y", "ticker")]
    need = ["r252", "vix_z"] + [c for c in X_cols if c.startswith("news_")][:1]
    first = panel.dropna(subset=need).index.min()
    cache = {"model": None, "fit_at": None, "cols": X_cols}

    def fn(d):
        if first is None or d < first + pd.DateOffset(years=min_train_years):
            return dict(MIX)
        if cache["fit_at"] is None or (d - cache["fit_at"]).days >= retrain * 365 / 252:
            tr = panel.loc[:d - pd.Timedelta(days=int(horizon * 1.6))].dropna(subset=["y"])
            tr = tr[tr.index >= first]
            mdl = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200,
                                                min_samples_leaf=60, random_state=0)
            cols = [c for c in X_cols if tr[c].notna().mean() > 0.5]
            mdl.fit(tr[cols], tr["y"])
            cache.update(model=mdl, fit_at=d, cols=cols)
        today = panel.loc[[d]] if d in panel.index else None
        if today is None or len(today) == 0:
            return dict(MIX)
        p = pd.Series(cache["model"].predict(today[cache["cols"]]), index=today["ticker"].values)
        best = p.sort_values(ascending=False).index[:top]
        return {t: 1.0 / top for t in best}
    return fn


# ------------------------------------------------------------------ catalogue
def catalogue(st, ex, macro, wnews, cnews):
    vix = ex["^INDIAVIX"]
    vix_hi = vix > vix.rolling(252).quantile(0.8)
    nifty = ex["^NSEI"]
    inr = macro["usdinr"].reindex(ex.index).ffill(limit=5)
    inr_spike = (inr / inr.shift(21) - 1) > 0.025
    brent = macro["brent"].reindex(ex.index).ffill(limit=5)
    oil_spike = (brent / brent.shift(21) - 1) > 0.20
    spx = macro["spx"].reindex(ex.index).ffill(limit=5)
    spx_down = spx < spx.rolling(200).mean()
    S = {}
    E = lambda name, fn, fam: S.__setitem__(name, ("etf", fn, fam, 63))
    D = lambda name, fn, fam: S.__setitem__(name, ("etf", fn, fam, 1))          # daily signal
    M = lambda name, fn, fam: S.__setitem__(name, ("etf", fn, fam, 21))         # monthly

    # --- buy & hold / static allocation
    E("ETF mix 50/20/15/15 (live benchmark)", static(MIX), "static")
    for t in CORE4 + ("BANKBEES",):
        E(f"Buy & hold {t}", static({t: 1.0}), "buy&hold")
    E("Static 40/20/20/20", static({"NIFTYBEES": .4, "JUNIORBEES": .2, "GOLDBEES": .2, "MON100": .2}), "static")
    E("Static 60 Nifty / 40 Gold", static({"NIFTYBEES": .6, "GOLDBEES": .4}), "static")
    E("Static 25×4 equal weight", static({t: .25 for t in CORE4}), "static")
    E("Static 70 Nifty / 30 Nasdaq", static({"NIFTYBEES": .7, "MON100": .3}), "static")
    # --- risk-based
    M("Inverse-vol risk parity (4 ETFs)", inverse_vol(ex), "risk-based")
    M("Vol-target 10% on ETF mix", vol_target(ex, target=0.10), "risk-based")
    M("Vol-target 14% on ETF mix", vol_target(ex, target=0.14), "risk-based")
    # --- trend following
    D("Trend: each ETF above 200-day avg", trend_filtered(ex), "trend")
    D("Trend: each ETF above 100-day avg", trend_filtered(ex, sma=100), "trend")
    D("Trend: NIFTY 50/200 golden cross", ma_cross(ex), "trend")
    D("Trend: NIFTY 50/200 cross, else gold", ma_cross(ex, rest={"GOLDBEES": 1.0}), "trend")
    D("Trend: NIFTY Donchian 55/20 breakout", donchian(ex), "trend")
    M("Trend: 12-month time-series momentum", tsmom(ex), "trend")
    M("Trend: 6-month time-series momentum", tsmom(ex, lb=126), "trend")
    # --- relative momentum / rotation
    for lb in (63, 126, 252):
        M(f"Dual momentum 4 ETFs top-2, {lb // 21}m", etf_dual_momentum(ex, top=2, lookbacks=(lb,)), "momentum")
    M("Dual momentum 4 ETFs top-1, 3-6-12m", etf_dual_momentum(ex, top=1), "momentum")
    M("Dual momentum 4 ETFs top-3, 3-6-12m", etf_dual_momentum(ex, top=3), "momentum")
    M("Sector/asset rotation 7 ETFs top-2, 6m", sector_rotation(ex), "momentum")
    M("Sector/asset rotation 7 ETFs top-3, 3m", sector_rotation(ex, top=3, lb=63), "momentum")
    # --- mean reversion (swing)
    D("Mean-rev: NIFTY RSI(2) dip in uptrend", rsi2_dip(ex), "mean-reversion")
    D("Mean-rev: RSI(2) dip, else ETF mix", rsi2_dip(ex, rest=MIX), "mean-reversion")
    D("Mean-rev: NIFTY Bollinger(20,2) dip", bollinger_dip(ex), "mean-reversion")
    # --- calendar
    D("Calendar: turn-of-month (last 3 + first 3 days)", turn_of_month(ex), "calendar")
    D("Calendar: turn-of-month, else gold", turn_of_month(ex, rest={"GOLDBEES": 1.0}), "calendar")
    D("Calendar: sell in May (May–Oct half gold)", sell_in_may(ex), "calendar")
    # --- macro / fear regime filters
    D("Regime: India VIX > 80th pct → 30% gold", regime(ex, vix_hi), "regime")
    D("Regime: rupee fell >2.5% in a month → defensive", regime(ex, inr_spike), "regime")
    D("Regime: crude +20% in a month → defensive", regime(ex, oil_spike), "regime")
    D("Regime: S&P 500 below 200-day → defensive", regime(ex, spx_down), "regime")
    D("Regime: NIFTY below 200-day → 40% mix", regime(ex, nifty < nifty.rolling(200).mean(),
                                                        risk_off={k: v * 0.4 for k, v in MIX.items()}), "regime")
    # --- news regime filters (GDELT world/India topics, 2018→)
    if len(wnews.columns):
        z = (wnews.rolling(5, min_periods=3).mean() - wnews.rolling(252, min_periods=120).mean()) / \
            wnews.rolling(252, min_periods=120).std()
        avgz = z.mean(axis=1)
        D("News: world+India tone very bad (avg z<-1.5) → defensive", regime(ex, avgz < -1.5), "news")
        D("News: world+India tone bad (avg z<-1) → defensive", regime(ex, avgz < -1.0), "news")
        for k in ("W_CONFLICT", "W_RECESSION", "W_INDIA_ECON", "W_TARIFF", "W_OIL", "W_RBI", "W_INDIA_POLITICS",
                  "W_INDIA_BORDER", "W_INDIA_ELECTION", "W_FOREIGN_FLOWS", "W_BANK_CRISIS", "W_INFLATION"):
            if k in z:
                D(f"News: {k[2:].title()} tone z<-2 → defensive", regime(ex, z[k] < -2), "news")
        D("News: world tone good (avg z>1) → 100% equity", regime(
            ex, avgz > 1.0, base=MIX, risk_off={"NIFTYBEES": .7, "JUNIORBEES": .3}), "news")
    # --- walk-forward ML
    M("ML: walk-forward boosted allocator (price+macro)", ml_allocator(ex, macro), "ml")
    if len(wnews.columns):
        M("ML: walk-forward boosted allocator (price+macro+news)", ml_allocator(ex, macro, wnews, min_train_years=2), "ml")
    # --- stock picking (NIFTY 50, survivorship-biased)
    K = lambda name, fn: S.__setitem__(name, ("stock", fn, "stocks", 21))
    K("Stocks: momentum 6 (NSE method)", stock_factor(st, sc_mom, 6))
    K("Stocks: low-vol 6", stock_factor(st, sc_lowvol, 6))
    K("Stocks: low-vol+momentum 6", stock_factor(st, sc_lowvol_mom, 6))
    K("Stocks: short-term reversal 6", stock_factor(st, sc_reversal, 6))
    K("Stocks: near 52-week high 6", stock_factor(st, sc_52w_high, 6))
    if len(cnews.columns):
        K("Stocks: improving news tone 6 (GDELT)", stock_factor(st, sc_news_tone(cnews), 6))
    S["Core-satellite: 60% mix + 40% low-vol+mom stocks"] = (
        "both", blend((0.6, static(MIX)), (0.4, stock_factor(st, sc_lowvol_mom, 4))), "stocks", 21)
    return S


# ------------------------------------------------------------------ evaluation
def _slice_stats(eq, beq, a, b):
    e, be = eq.loc[a:b], beq.reindex(eq.index).loc[a:b]
    if len(e) < 60:
        return None
    r, br = e.pct_change().dropna(), be.pct_change().dropna()
    x = (r - br).dropna()
    yrs = (e.index[-1] - e.index[0]).days / 365.25
    cagr = (e.iloc[-1] / e.iloc[0]) ** (1 / yrs) - 1
    bcagr = (be.iloc[-1] / be.iloc[0]) ** (1 / yrs) - 1
    sd = x.std()
    return dict(cagr=100 * cagr, bench_cagr=100 * bcagr, excess=100 * (cagr - bcagr),
                sharpe=float(r.mean() / r.std() * np.sqrt(252)) if r.std() > 0 else 0.0,
                maxdd=100 * float((e / e.cummax() - 1).min()),
                bench_maxdd=100 * float((be / be.cummax() - 1).min()),
                ir=float(x.mean() / sd * np.sqrt(252)) if sd > 0 else 0.0,
                t=float(x.mean() / sd * np.sqrt(len(x))) if sd > 0 else 0.0,
                years=round(yrs, 1))


def run():
    st, ex = load()
    macro = load_macro()
    both = st.join(ex, how="outer").sort_index().ffill(limit=3)
    wnews = load_world_news(ex.index)
    cnews = load_company_news(st.index)
    S = catalogue(st, ex, macro, wnews, cnews)
    curves = {}
    for name, (kind, fn, fam, reb) in S.items():
        close = {"etf": ex, "stock": st, "both": both}[kind]
        start = ETF_START if kind == "etf" else STOCK_START
        eq, fees, trades = simulate(close, fn, start, rebalance_days=reb)
        curves[name] = (eq, fam, kind, fees, trades)
        print(f"[zoo] {name}: end ₹{eq.iloc[-1]:,.0f}, {trades} trades", flush=True)
    bench_name = "ETF mix 50/20/15/15 (live benchmark)"
    bench_full = curves[bench_name][0]
    # a second benchmark started in 2020 for stock strategies
    bench_2020, _, _ = simulate(ex, static(MIX), STOCK_START, rebalance_days=63)
    rows = []
    for name, (eq, fam, kind, fees, trades) in curves.items():
        beq = bench_full if kind == "etf" else bench_2020
        design_start = ETF_START if kind == "etf" else STOCK_START
        d = _slice_stats(eq, beq, design_start, DESIGN_END)
        h = _slice_stats(eq, beq, HOLDOUT_START, None)
        yrs_total = (eq.index[-1] - eq.index[0]).days / 365.25
        rows.append(dict(strategy=name, family=fam, kind=kind, design=d, holdout=h,
                         trades_per_year=round(trades / yrs_total, 1), fees=round(fees)))
    # selection on DESIGN only
    cands = [r for r in rows if r["strategy"] != bench_name and r["design"] and r["design"]["ir"] > 0]
    cands.sort(key=lambda r: -r["design"]["ir"])
    picked = cands[:TOP_K]
    for r in rows:
        r["selected"] = r in picked
        h = r["holdout"]
        r["passes"] = bool(r["selected"] and h and h["excess"] > 0 and h["t"] >= T_MIN
                           and h["maxdd"] >= h["bench_maxdd"] - DD_SLACK)
    return rows, picked, bench_name


def _f(x, nd=1, pct=True):
    return "n/a" if x is None else (f"{x:+.{nd}f}%" if pct else f"{x:.{nd}f}")


def report(rows, picked, bench_name):
    import datetime as dt
    today = dt.date.today().isoformat()
    b = next(r for r in rows if r["strategy"] == bench_name)
    winners = [r for r in rows if r["passes"]]
    n_all_t2 = sum(1 for r in rows if r["holdout"] and r["holdout"]["t"] >= T_MIN and r["strategy"] != bench_name)
    L = [f"# Strategy zoo — {today}", "",
         f"{len(rows) - 1} delivery strategies tested against the live ETF mix under one fixed protocol "
         f"(see the top of `bot/strategy_zoo.py`). Design period ≤ {DESIGN_END}; holdout {HOLDOUT_START} → latest. "
         f"₹10,000, whole shares, Indian costs, signals from the previous close.", "",
         f"**ETF mix (benchmark):** design CAGR {_f(b['design']['cagr'])}, Sharpe {b['design']['sharpe']:.2f}, "
         f"worst drawdown {_f(b['design']['maxdd'])} · holdout CAGR {_f(b['holdout']['cagr'])}, "
         f"Sharpe {b['holdout']['sharpe']:.2f}, worst drawdown {_f(b['holdout']['maxdd'])}.", ""]
    if winners:
        L += ["## Decision: a strategy passed", ""]
        for w in winners:
            L.append(f"- ✅ **{w['strategy']}**: holdout excess {_f(w['holdout']['excess'])}/yr, t = {w['holdout']['t']:.2f}. "
                     "It can go live only with Zaid's OK.")
    else:
        L += ["## Decision: nothing passed — the ETF mix stays live", "",
              f"None of the {TOP_K} strategies chosen on design years beat the ETF mix on the holdout with "
              f"t ≥ {T_MIN:g} (after costs, without a much deeper drawdown)."]
    L += ["", f"For scale: across all {len(rows) - 1} strategies, {n_all_t2} cleared t ≥ {T_MIN:g} on the holdout. "
          f"With this many tries, about {max(1, round(0.025 * (len(rows) - 1)))} would do that by pure luck, "
          "which is why only the pre-selected five count.", "",
          f"## The {TOP_K} chosen on design years only", "",
          "| Strategy | Design excess/yr · IR | Holdout CAGR | Holdout excess/yr | t | Holdout worst DD | Pass |",
          "|---|---|---|---|---|---|---|"]
    for r in picked:
        d, h = r["design"], r["holdout"]
        L.append(f"| {r['strategy']} | {_f(d['excess'])} · {d['ir']:.2f} | {_f(h['cagr'] if h else None)} | "
                 f"{_f(h['excess'] if h else None)} | {h['t']:.2f} | {_f(h['maxdd'] if h else None)} | "
                 f"{'✅' if r['passes'] else '❌'} |")
    L += ["", "## Every strategy", "",
          "| Family | Strategy | Design CAGR · Sharpe · DD | Design excess · IR | Holdout CAGR · Sharpe · DD | Holdout excess · t | Trades/yr |",
          "|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["family"], -(r["design"]["ir"] if r["design"] else -9))):
        d, h = r["design"], r["holdout"]
        ds = f"{_f(d['cagr'])} · {d['sharpe']:.2f} · {_f(d['maxdd'], 0)}" if d else "n/a"
        dx = f"{_f(d['excess'])} · {d['ir']:.2f}" if d else "n/a"
        hs = f"{_f(h['cagr'])} · {h['sharpe']:.2f} · {_f(h['maxdd'], 0)}" if h else "n/a"
        hx = f"{_f(h['excess'])} · {h['t']:.2f}" if h else "n/a"
        L.append(f"| {r['family']} | {r['strategy']}{' ⭐' if r['selected'] else ''} | {ds} | {dx} | {hs} | {hx} | {r['trades_per_year']} |")
    L += ["", "## Caveats",
          "- Stock strategies use today's NIFTY 50 members, so their past looks better than it really was; they start in 2020.",
          "- News strategies rely on GDELT, which starts in 2018, so their design period is only ~5 years.",
          "- The cost model charges stock-level STT on ETFs, so frequent-trading ETF strategies are judged slightly harshly.",
          "- The ETF mix itself was picked on 31 Dec 2026 with knowledge of 2025–26, which tilts this contest in its favour.",
          "- Passing this test is evidence, not a guarantee. Past results don't predict future returns."]
    OUT_MD.write_text("\n".join(L) + "\n")
    OUT_JSON.write_text(json.dumps(dict(date=today, benchmark=bench_name, rows=rows,
                                        passed=[w["strategy"] for w in winners]), indent=1, default=float))
    print("\n".join(L[:20]))
    return winners


def main():
    rows, picked, bench = run()
    report(rows, picked, bench)


if __name__ == "__main__":
    main()
