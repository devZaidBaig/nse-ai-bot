# Strategy zoo — 2027-01-02

55 delivery strategies tested against the live ETF mix under one fixed protocol (see the top of `bot/strategy_zoo.py`). Design period ≤ 2022-12-31; holdout 2023-01-01 → latest. ₹10,000, whole shares, Indian costs, signals from the previous close.

**ETF mix (benchmark):** design CAGR +12.9%, Sharpe 1.13, worst drawdown -27.0% · holdout CAGR +16.1%, Sharpe 1.48, worst drawdown -12.1%.

## Decision: nothing passed — the ETF mix stays live

None of the 5 strategies chosen on design years beat the ETF mix on the holdout with t ≥ 2 (after costs, without a much deeper drawdown).

For scale: across all 55 strategies, 3 cleared t ≥ 2 on the holdout. With this many tries, about 1 would do that by pure luck, which is why only the pre-selected five count.

## The 5 chosen on design years only

| Strategy | Design excess/yr · IR | Holdout CAGR | Holdout excess/yr | t | Holdout worst DD | Pass |
|---|---|---|---|---|---|---|
| Stocks: near 52-week high 6 | +21.6% · 1.27 | +8.8% | -8.1% | -1.21 | -17.5% | ❌ |
| Stocks: low-vol+momentum 6 | +16.1% · 1.00 | +11.1% | -5.8% | -0.83 | -21.9% | ❌ |
| Stocks: momentum 6 (NSE method) | +11.7% · 0.72 | +15.6% | -1.3% | -0.01 | -26.9% | ❌ |
| News: Recession tone z<-2 → defensive | +0.5% · 0.54 | +15.8% | -0.3% | -0.61 | -12.1% | ❌ |
| News: Rbi tone z<-2 → defensive | +0.4% · 0.45 | +17.1% | +1.0% | 1.78 | -11.3% | ❌ |

## Every strategy

| Family | Strategy | Design CAGR · Sharpe · DD | Design excess · IR | Holdout CAGR · Sharpe · DD | Holdout excess · t | Trades/yr |
|---|---|---|---|---|---|---|
| buy&hold | Buy & hold MON100 | +19.8% · 0.91 · -37% | +6.9% · 0.41 | +32.4% · 1.40 · -26% | +16.3% · 1.73 | 0.1 |
| buy&hold | Buy & hold JUNIORBEES | +13.5% · 0.82 · -39% | +0.6% · 0.13 | +14.8% · 0.97 · -26% | -1.3% · -0.10 | 0.1 |
| buy&hold | Buy & hold BANKBEES | +12.9% · 0.65 · -47% | -0.0% · 0.12 | +10.4% · 0.78 · -18% | -5.7% · -0.95 | 0.1 |
| buy&hold | Buy & hold NIFTYBEES | +12.6% · 0.85 · -36% | -0.3% · 0.04 | +9.6% · 0.87 · -15% | -6.5% · -1.86 | 0.1 |
| buy&hold | Buy & hold GOLDBEES | +4.9% · 0.43 · -25% | -8.1% · -0.44 | +21.1% · 1.06 · -32% | +5.0% · 0.63 | 0.1 |
| calendar | Calendar: turn-of-month (last 3 + first 3 days) | +5.3% · 0.66 · -24% | -7.7% · -0.70 | +3.9% · 0.63 · -15% | -12.2% · -2.43 | 24.1 |
| calendar | Calendar: sell in May (May–Oct half gold) | +5.0% · 0.54 · -28% | -7.9% · -0.89 | +13.1% · 1.29 · -11% | -3.0% · -0.78 | 8.6 |
| calendar | Calendar: turn-of-month, else gold | -4.2% · -0.23 · -49% | -17.1% · -1.11 | +1.8% · 0.19 · -35% | -14.4% · -1.65 | 48.1 |
| mean-reversion | Mean-rev: NIFTY Bollinger(20,2) dip | +3.8% · 0.43 · -35% | -9.2% · -0.88 | +6.6% · 1.08 · -9% | -9.5% · -1.94 | 7.5 |
| mean-reversion | Mean-rev: NIFTY RSI(2) dip in uptrend | +2.7% · 0.49 · -12% | -10.3% · -0.93 | +1.5% · 0.36 · -5% | -14.6% · -2.72 | 17.1 |
| mean-reversion | Mean-rev: RSI(2) dip, else ETF mix | +4.8% · 0.45 · -34% | -8.1% · -2.38 | +7.7% · 0.75 · -16% | -8.4% · -5.53 | 68.9 |
| ml | ML: walk-forward boosted allocator (price+macro+news) | +11.9% · 1.02 · -27% | -1.0% · -0.22 | +19.1% · 1.30 · -24% | +3.0% · 0.69 | 9.1 |
| ml | ML: walk-forward boosted allocator (price+macro) | +8.0% · 0.61 · -40% | -4.9% · -0.58 | +27.1% · 1.68 · -19% | +11.0% · 2.24 | 13.9 |
| momentum | Dual momentum 4 ETFs top-2, 6m | +12.8% · 0.96 · -21% | -0.1% · 0.02 | +20.3% · 1.24 · -16% | +4.2% · 0.83 | 9.2 |
| momentum | Sector/asset rotation 7 ETFs top-2, 6m | +11.7% · 0.72 · -32% | -1.2% · -0.01 | +15.5% · 0.88 · -24% | -0.6% · 0.10 | 13.0 |
| momentum | Dual momentum 4 ETFs top-2, 3m | +11.6% · 0.90 · -25% | -1.3% · -0.09 | +21.2% · 1.42 · -14% | +5.1% · 0.97 | 11.9 |
| momentum | Dual momentum 4 ETFs top-3, 3-6-12m | +11.4% · 1.06 · -17% | -1.5% · -0.18 | +20.6% · 1.46 · -17% | +4.4% · 1.17 | 9.1 |
| momentum | Dual momentum 4 ETFs top-1, 3-6-12m | +6.7% · 0.44 · -28% | -6.2% · -0.27 | +20.3% · 0.90 · -25% | +4.2% · 0.60 | 5.6 |
| momentum | Sector/asset rotation 7 ETFs top-3, 3m | +8.6% · 0.64 · -27% | -4.3% · -0.31 | +18.7% · 1.31 · -15% | +2.6% · 0.60 | 21.0 |
| momentum | Dual momentum 4 ETFs top-2, 12m | +8.5% · 0.67 · -21% | -4.5% · -0.40 | +21.4% · 1.27 · -20% | +5.3% · 1.00 | 6.6 |
| news | News: Recession tone z<-2 → defensive ⭐ | +13.5% · 1.15 · -27% | +0.5% · 0.54 | +15.8% · 1.43 · -12% | -0.3% · -0.61 | 1.4 |
| news | News: Rbi tone z<-2 → defensive ⭐ | +13.4% · 1.14 · -27% | +0.4% · 0.45 | +17.1% · 1.53 · -11% | +1.0% · 1.78 | 2.9 |
| news | News: world+India tone very bad (avg z<-1.5) → defensive | +13.4% · 1.15 · -27% | +0.5% · 0.34 | +16.5% · 1.52 · -10% | +0.4% · 0.30 | 4.4 |
| news | News: world+India tone bad (avg z<-1) → defensive | +13.0% · 1.16 · -22% | +0.1% · 0.01 | +13.7% · 1.35 · -11% | -2.5% · -1.29 | 6.9 |
| news | News: world tone good (avg z>1) → 100% equity | +12.9% · 1.10 · -28% | -0.1% · -0.02 | +15.6% · 1.39 · -13% | -0.6% · -0.90 | 7.5 |
| news | News: India_Econ tone z<-2 → defensive | +12.7% · 1.09 · -27% | -0.2% · -0.10 | +15.2% · 1.34 · -12% | -1.0% · -1.06 | 4.0 |
| news | News: Conflict tone z<-2 → defensive | +12.6% · 1.08 · -28% | -0.4% · -0.17 | +16.7% · 1.51 · -11% | +0.6% · 0.55 | 6.5 |
| news | News: Oil tone z<-2 → defensive | +12.5% · 1.08 · -28% | -0.4% · -0.24 | +15.1% · 1.40 · -11% | -1.0% · -0.83 | 7.1 |
| news | News: Tariff tone z<-2 → defensive | +12.1% · 1.05 · -29% | -0.9% · -0.50 | +15.9% · 1.45 · -12% | -0.2% · -0.38 | 4.8 |
| regime | Regime: S&P 500 below 200-day → defensive | +12.4% · 1.31 · -15% | -0.5% · -0.10 | +13.3% · 1.32 · -11% | -2.8% · -1.12 | 25.2 |
| regime | Regime: rupee fell >2.5% in a month → defensive | +9.8% · 0.98 · -23% | -3.1% · -0.48 | +14.0% · 1.30 · -12% | -2.2% · -1.89 | 32.0 |
| regime | Regime: India VIX > 80th pct → 30% gold | +7.1% · 0.79 · -20% | -5.8% · -0.72 | +5.8% · 0.68 · -14% | -10.3% · -3.37 | 42.8 |
| regime | Regime: NIFTY below 200-day → 40% mix | +7.5% · 0.83 · -20% | -5.4% · -1.06 | +14.0% · 1.62 · -9% | -2.2% · -0.94 | 37.4 |
| regime | Regime: crude +20% in a month → defensive | +10.2% · 0.91 · -28% | -2.7% · -1.10 | +15.3% · 1.44 · -10% | -0.9% · -0.50 | 18.1 |
| risk-based | Inverse-vol risk parity (4 ETFs) | +12.4% · 1.23 · -24% | -0.5% · -0.18 | +20.4% · 1.77 · -12% | +4.2% · 2.88 | 4.8 |
| risk-based | Vol-target 14% on ETF mix | +11.7% · 1.03 · -27% | -1.2% · -0.65 | +15.3% · 1.35 · -13% | -0.8% · -0.85 | 2.1 |
| risk-based | Vol-target 10% on ETF mix | +10.4% · 1.00 · -26% | -2.6% · -1.01 | +15.8% · 1.60 · -12% | -0.3% · -0.37 | 5.4 |
| static | Static 70 Nifty / 30 Nasdaq | +14.7% · 1.09 · -31% | +1.7% · 0.35 | +16.0% · 1.34 · -13% | -0.1% · 0.01 | 0.5 |
| static | Static 40/20/20/20 | +13.5% · 1.20 · -25% | +0.6% · 0.26 | +17.2% · 1.47 · -13% | +1.1% · 1.21 | 0.9 |
| static | Static 25×4 equal weight | +13.7% · 1.23 · -23% | +0.7% · 0.16 | +20.2% · 1.58 · -14% | +4.1% · 2.16 | 1.1 |
| static | ETF mix 50/20/15/15 (live benchmark) | +12.9% · 1.13 · -27% | +0.0% · 0.00 | +16.1% · 1.48 · -12% | +0.0% · 0.00 | 1.0 |
| static | Static 60 Nifty / 40 Gold | +10.1% · 0.93 · -26% | -2.9% · -0.56 | +12.8% · 1.14 · -17% | -3.3% · -1.08 | 0.2 |
| stocks | Stocks: near 52-week high 6 ⭐ | +35.4% · 1.68 · -18% | +21.6% · 1.27 | +8.8% · 0.69 · -18% | -8.1% · -1.21 | 81.1 |
| stocks | Stocks: low-vol+momentum 6 ⭐ | +29.9% · 1.54 · -18% | +16.1% · 1.00 | +11.1% · 0.81 · -22% | -5.8% · -0.83 | 44.1 |
| stocks | Stocks: momentum 6 (NSE method) ⭐ | +25.5% · 1.12 · -34% | +11.7% · 0.72 | +15.6% · 0.91 · -27% | -1.3% · -0.01 | 46.6 |
| stocks | Core-satellite: 60% mix + 40% low-vol+mom stocks | +16.9% · 1.22 · -23% | +3.1% · 0.41 | +12.9% · 1.30 · -12% | -3.9% · -1.58 | 29.0 |
| stocks | Stocks: improving news tone 6 (GDELT) | +18.4% · 0.88 · -37% | +4.6% · 0.39 | +14.7% · 0.99 · -23% | -2.2% · -0.23 | 99.3 |
| stocks | Stocks: short-term reversal 6 | +14.5% · 0.68 · -34% | +0.7% · 0.16 | +10.1% · 0.73 · -20% | -6.7% · -0.92 | 121.3 |
| stocks | Stocks: low-vol 6 | +10.1% · 0.69 · -25% | -3.8% · -0.29 | +7.2% · 0.80 · -15% | -9.6% · -2.05 | 22.6 |
| trend | Trend: NIFTY 50/200 cross, else gold | +8.7% · 0.66 · -36% | -4.3% · -0.31 | +3.7% · 0.33 · -29% | -12.4% · -1.89 | 2.9 |
| trend | Trend: 6-month time-series momentum | +10.5% · 1.22 · -13% | -2.4% · -0.35 | +12.4% · 1.50 · -9% | -3.7% · -1.25 | 8.3 |
| trend | Trend: NIFTY Donchian 55/20 breakout | +5.5% · 0.68 · -11% | -7.4% · -0.69 | +4.8% · 0.75 · -8% | -11.4% · -2.18 | 6.4 |
| trend | Trend: NIFTY 50/200 golden cross | +6.0% · 0.55 · -36% | -7.0% · -0.71 | +5.5% · 0.68 · -14% | -10.6% · -2.34 | 1.5 |
| trend | Trend: each ETF above 100-day avg | +6.4% · 0.79 · -18% | -6.6% · -0.80 | +14.4% · 1.88 · -6% | -1.7% · -0.57 | 39.8 |
| trend | Trend: each ETF above 200-day avg | +5.3% · 0.64 · -18% | -7.7% · -1.03 | +13.1% · 1.56 · -7% | -3.0% · -1.12 | 33.1 |
| trend | Trend: 12-month time-series momentum | +5.7% · 0.62 · -28% | -7.2% · -1.22 | +13.3% · 1.34 · -13% | -2.8% · -1.32 | 7.1 |

## Caveats
- Stock strategies use today's NIFTY 50 members, so their past looks better than it really was; they start in 2020.
- News strategies rely on GDELT, which starts in 2018, so their design period is only ~5 years.
- The cost model charges stock-level STT on ETFs, so frequent-trading ETF strategies are judged slightly harshly.
- The ETF mix itself was picked on 31 Dec 2026 with knowledge of 2025–26, which tilts this contest in its favour.
- Passing this test is evidence, not a guarantee. Past results don't predict future returns.
