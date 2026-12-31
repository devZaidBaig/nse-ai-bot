"""Offline strategy lab: compare simple, well-documented strategies with the live AI on the same
real data, ₹10,000 account, whole shares and the bot's own Indian cost model.

    python -m bot.strategy_lab            # needs state/data/prices/*.csv (python -m bot.lab export)

Rules of the comparison (decided before looking at results):
  * Signals use data up to the PREVIOUS close; trades fill at today's close (no look-ahead).
  * Design period 2020-01 → 2024-12 is where choices may be made; 2025-01 → today is the test.
  * The stock universe is today's NIFTY 50 (survivorship bias: flatters stock strategies, not ETFs).
"""
import numpy as np
import pandas as pd

from . import config
from .portfolio import cost

P = config.STATE_DIR / "data" / "prices"
CASH_YIELD = 0.055          # parked cash ≈ liquid fund / LIQUIDBEES (~5.5%/yr)
DESIGN_END = "2024-12-31"


from .etf import despike as _despike   # same cleaning as the live bot


def load():
    st = pd.read_csv(P / "stocks_close.csv", index_col=0, parse_dates=True)
    ex = pd.read_csv(P / "etf_index_close.csv", index_col=0, parse_dates=True)
    ex = _despike(ex)
    st = st.ffill(limit=3)
    return st, ex


# ---------------------------------------------------------------- simulator
def simulate(close: pd.DataFrame, weights_fn, start, end=None, rebalance_days=21, capital=10_000.0,
             cash_yield=CASH_YIELD, drift_band=0.25, min_trade=0.03):
    """Daily mark-to-market, rebalance every `rebalance_days` trading days.
    weights_fn(date_of_signal) -> dict ticker -> weight (sum ≤ 1; the rest is cash).
    A held stock is only resized if it is more than `drift_band` away from target (saves DP fees)."""
    days = close.loc[start:end].index
    cash, pos, eq, fees, trades = capital, {}, [], 0.0, 0
    daily_cash = (1 + cash_yield) ** (1 / 252) - 1
    last_reb = None
    for i, d in enumerate(days):
        px = close.loc[d]
        cash *= 1 + daily_cash
        if last_reb is None or i - last_reb >= rebalance_days:
            prev = close.index[close.index.get_loc(d) - 1]
            w = {t: x for t, x in weights_fn(prev).items() if x > 0 and pd.notna(px.get(t))}
            total = cash + sum(n * px[t] for t, n in pos.items())
            want = {t: int(total * x / px[t]) for t, x in w.items()}
            # sells
            for t in list(pos):
                have, tgt = pos[t], want.get(t, 0)
                if tgt == 0 or (have - tgt > 0 and (have - tgt) / have > drift_band
                                and (have - tgt) * px[t] > min_trade * total):
                    n = have - tgt
                    v = n * px[t]; f = cost(v, "SELL")
                    cash += v - f; fees += f; trades += 1
                    pos[t] = tgt
                    if pos[t] == 0:
                        del pos[t]
            # buys (biggest targets first)
            for t in sorted(want, key=lambda t: -w[t]):
                have, tgt = pos.get(t, 0), want[t]
                if tgt > have and ((have == 0) or (tgt - have) / max(have, 1) > drift_band) \
                        and (tgt - have) * px[t] > min_trade * total:
                    n = tgt - have
                    while n > 0 and n * px[t] + cost(n * px[t], "BUY") > cash:
                        n -= 1
                    if n > 0:
                        v = n * px[t]; f = cost(v, "BUY")
                        cash -= v + f; fees += f; trades += 1
                        pos[t] = have + n
            last_reb = i
        eq.append(cash + sum(n * px[t] for t, n in pos.items() if pd.notna(px[t])))
    return pd.Series(eq, index=days), fees, trades


def stats(eq: pd.Series, bench: pd.Series, fees=0.0, trades=0):
    r = eq.pct_change().dropna()
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    b = bench.reindex(eq.index).ffill()
    return dict(ret=100 * (eq.iloc[-1] / eq.iloc[0] - 1), cagr=100 * ((eq.iloc[-1] / eq.iloc[0]) ** (1 / yrs) - 1),
                nifty_cagr=100 * ((b.iloc[-1] / b.iloc[0]) ** (1 / yrs) - 1),
                sharpe=r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else 0,
                maxdd=100 * (eq / eq.cummax() - 1).min(), fees=fees, trades=trades)


# ---------------------------------------------------------------- strategies
def _affordable(px, budget):
    return px[px <= budget].index


def stock_factor(st, score_fn, n=6, budget_frac=None, capital_ref=None):
    """Top-n stocks by score_fn (higher = better) among those where 1 share fits the per-stock budget."""
    rets = st.pct_change(fill_method=None)
    vol = rets.rolling(252, min_periods=200).std()

    def fn(d, _eq=[None]):
        px = st.loc[d]
        s = score_fn(d, st, rets, vol).dropna()
        budget = 10_000 / n * 1.0          # approx; equity drifts, fine for the eligibility screen
        s = s[s.index.isin(_affordable(px.dropna(), budget * 1.2))]
        top = s.sort_values(ascending=False).index[:n]
        return {t: 1.0 / n for t in top}
    return fn


def sc_lowvol(d, st, rets, vol):
    return -vol.loc[d]


def sc_mom(d, st, rets, vol):
    """NSE Momentum-30 style: average z-score of 6m and 12m return divided by volatility."""
    i = st.index.get_loc(d)
    if i < 260:
        return pd.Series(dtype=float)
    r6 = st.iloc[i] / st.iloc[i - 126] - 1
    r12 = st.iloc[i] / st.iloc[i - 252] - 1
    v = vol.loc[d] * np.sqrt(252)
    a, b = r6 / v, r12 / v
    z = lambda x: (x - x.mean()) / x.std()
    return (z(a) + z(b)) / 2


def sc_lowvol_mom(d, st, rets, vol):
    m = sc_mom(d, st, rets, vol)
    lv = -vol.loc[d]
    z = lambda x: (x - x.mean()) / x.std()
    return (z(m) + z(lv)) / 2


def sc_reversal(d, st, rets, vol):
    i = st.index.get_loc(d)
    return -(st.iloc[i] / st.iloc[i - 21] - 1)


def etf_hold(t):
    return lambda d: {t: 1.0}


def etf_trend(ex, t="NIFTYBEES", idx="^NSEI", sma=200):
    def fn(d):
        b = ex[idx].loc[:d].dropna()
        return {t: 1.0} if len(b) < sma or b.iloc[-1] > b.iloc[-sma:].mean() else {}
    return fn


def etf_dual_momentum(ex, assets=("NIFTYBEES", "JUNIORBEES", "GOLDBEES", "MON100"), top=2, lookbacks=(63, 126, 252)):
    """Relative + absolute momentum: hold the top `top` assets by average 3/6/12-month return,
    each only if that return beats cash; otherwise that slice stays in cash."""
    def fn(d):
        sub = ex[list(assets)].loc[:d].dropna(how="all")
        scores = {}
        for a in assets:
            s = sub[a].dropna()
            if len(s) < max(lookbacks) + 1:
                continue
            scores[a] = np.mean([s.iloc[-1] / s.iloc[-1 - L] - 1 for L in lookbacks])
        hurdle = CASH_YIELD * np.mean(lookbacks) / 252
        best = sorted(scores, key=lambda a: -scores[a])[:top]
        return {a: 1.0 / top for a in best if scores[a] > hurdle}
    return fn


def blend(*parts):
    """blend((w1, fn1), (w2, fn2)) -> combined weights."""
    def fn(d):
        out = {}
        for w, f in parts:
            for t, x in f(d).items():
                out[t] = out.get(t, 0) + w * x
        return out
    return fn


# ---------------------------------------------------------------- live AI replica
def ml_equity(st, start, end=None):
    """Run the bot's real engine (current model config, price factors) on the exported prices."""
    from . import features
    from .engine import step
    from .portfolio import Portfolio
    vol = pd.read_csv(P / "stocks_volume.csv", index_col=0, parse_dates=True).reindex_like(st)
    ex = load()[1]
    bench = ex["^NSEI"].dropna()
    close = st.reindex(bench.index).ffill(limit=3).dropna(how="all")
    vol = vol.reindex(close.index)
    panel = features.build(close, vol, bench, None, None)
    pf, ctx = Portfolio(cash=10_000), {}
    for d in close.loc[start:end].index:
        step(pf, panel, close, bench, d, ctx, retrain_every_days=28)
    eq = pd.Series({pd.Timestamp(e["date"]): e["equity"] for e in pf.equity})
    return eq, sum(t["fees"] for t in pf.trades), len(pf.trades)


def strategies(st, ex):
    both = st.join(ex, how="outer").sort_index().ffill(limit=3)
    S = {
        "NIFTYBEES buy & hold": (ex, etf_hold("NIFTYBEES")),
        "NIFTYBEES + 200-day trend filter": (ex, etf_trend(ex)),
        "ETF dual momentum (Nifty/Next50/Gold/Nasdaq, top 2)": (ex, etf_dual_momentum(ex)),
        "ETF dual momentum (Nifty/Next50/Gold, top 1)": (ex, etf_dual_momentum(ex, ("NIFTYBEES", "JUNIORBEES", "GOLDBEES"), top=1)),
        "Low-vol 6 stocks": (st, stock_factor(st, sc_lowvol, 6)),
        "Momentum 6 stocks (NSE method)": (st, stock_factor(st, sc_mom, 6)),
        "Low-vol+momentum 6 stocks": (st, stock_factor(st, sc_lowvol_mom, 6)),
        "Reversal 6 stocks": (st, stock_factor(st, sc_reversal, 6)),
        "Low-vol+momentum 3 stocks": (st, stock_factor(st, sc_lowvol_mom, 3)),
        "Core 60% NIFTYBEES + 40% low-vol+mom 4 stocks": (both, blend((0.6, etf_hold("NIFTYBEES")),
                                                                     (0.4, stock_factor(st, sc_lowvol_mom, 4)))),
        "Core 50% dual-mom ETF + 50% low-vol+mom 4 stocks": (both, blend((0.5, etf_dual_momentum(ex)),
                                                                        (0.5, stock_factor(st, sc_lowvol_mom, 4)))),
    }
    return S


def run(periods=None, include_ml=True):
    st, ex = load()
    bench = ex["^NSEI"].dropna()
    periods = periods or {"design 2020–24": ("2020-01-01", DESIGN_END), "test 2025–26": ("2025-01-01", None),
                          "last 12m": (str((st.index[-1] - pd.DateOffset(years=1)).date()), None),
                          "live period (2 Nov–)": ("2026-11-02", None)}
    rows = []
    S = strategies(st, ex)
    for name, (close, fn) in S.items():
        for pname, (a, b) in periods.items():
            eq, f, n = simulate(close, fn, a, b)
            rows.append(dict(strategy=name, period=pname, **stats(eq, bench, f, n)))
        print("done", name, flush=True)
    if include_ml:
        for pname, (a, b) in periods.items():
            try:
                eq, f, n = ml_equity(st, a, b)
                rows.append(dict(strategy="Live AI (price·P2, 3 stocks)", period=pname, **stats(eq, bench, f, n)))
            except Exception as e:
                print("ml failed", pname, e)
        print("done ML", flush=True)
    return pd.DataFrame(rows)


def yearly(names=None):
    st, ex = load()
    S = strategies(st, ex)
    out = {}
    for name, (close, fn) in S.items():
        if names and name not in names:
            continue
        eq, _, _ = simulate(close, fn, "2020-01-01")
        out[name] = eq.resample("YE").last().pct_change().fillna(eq.resample("YE").last().iloc[0] / 10_000 - 1) * 100
    nb = ex["^NSEI"].dropna().loc["2019-12-31":].resample("YE").last().pct_change().dropna() * 100
    out["NIFTY index"] = nb
    df = pd.DataFrame(out)
    df.index = df.index.year
    return df.round(1)


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    df = run()
    for p, g in df.groupby("period", sort=False):
        print(f"\n## {p}")
        print(g.drop(columns="period").set_index("strategy").round(2).to_string())
    print("\n## Calendar-year returns (%)")
    print(yearly().T.to_string())
