# Strategy research — 31 Dec 2026

Why: from 2 Nov to 30 Dec 2026 the live AI went **−8.4%** while NIFTY went **+6.9%**.

Method: `python -m bot.strategy_lab`. Every strategy runs on the same real prices (`python -m bot.lab export`) with a ₹10,000 account, whole shares and the bot's Indian cost model. Signals use the previous close. Results are averaged over 3 start dates, so they don't hinge on one lucky rebalance day.
Eras: **2013–19** was never looked at while choosing (ETF strategies only, because stock data starts in 2019). **2020–24** is the design period. **2025–26** is the test.

## 1. The live AI has no measurable edge
- Training report: out-of-sample IC is 0.03 (t = 1.16, not significant). Its top-3 picks averaged −0.34%/month vs the median stock.
- A replica of the live engine on exported prices gives 2021–24 +35.6% CAGR (survivorship-biased). The 2025–26 test gives **−14.2%** against NIFTYBEES at +8.2%. The live period gives −9.4%, which matches the real −8.4%.

## 2. Simple stock factors also failed in 2025–26
| Strategy (₹10k, monthly) | 2020–24 CAGR / Sharpe | 2025–26 return |
|---|---|---|
| Momentum, 6 stocks (NSE method) | 30.2% / 1.36 | −13.6% |
| Low-vol + momentum, 6 stocks | 28.3% / 1.56 | −4.4% |
| Low-vol, 6 stocks | 12.1% / 0.93 | +6.4% |
| Short-term reversal, 6 stocks | 15.5% / 0.79 | −17.0% |
| NIFTYBEES buy & hold | 15.4% / 0.95 | +8.2% |

The 2020–24 stock results are flattered because the universe is today's NIFTY 50 (survivorship bias). Picking from 50 large caps with a ₹10k, 3–6 stock account is mostly noise.

## 3. ETF approaches across all three eras (CAGR · Sharpe · worst drawdown)
| Strategy | 2013–19 | 2020–24 | 2025–26 |
|---|---|---|---|
| NIFTYBEES buy & hold | 12.9% · 0.99 · −21.6% | 15.4% · 0.95 · −36.3% | 4.8% · 0.45 · −14.8% |
| NIFTY 200-day trend filter | 7.9% · 0.77 | 8.9% · 0.75 | −0.3% · 0.00 |
| Dual momentum (Nifty/Next50/Gold/Nasdaq, top 2, 3-6-12m) | 8.8% · 0.72 | 18.0% · 1.27 | 21.5% · 1.09 |
| Dual momentum (same, top 2, 6m) | 12.7% · 1.01 | 19.0% · 1.34 | 20.3% · 1.09 |
| **Static 50% Nifty / 20% Next50 / 15% Gold / 15% Nasdaq, quarterly** | **13.8% · 1.34 · −12.6%** | **17.9% · 1.35 · −27.5%** | **10.9% · 0.96 · −12.3%** |
| Static 40/20/20/20 | 13.9% · 1.39 | 18.8% · 1.45 | 12.0% · 0.99 |
| 60% NIFTYBEES + 40% low-vol+mom stocks | n/a | 16.1% · 1.17 | 4.3% · 0.52 |

Dual momentum's results depended on the lookback (3-6-12m was weak in 2013–19), and its edge came largely from catching gold's run in 2025. The fixed mix beat NIFTYBEES on return, Sharpe and drawdown in **every** era with no parameters to tune, so it went live. 50/20/15/15 was chosen over the slightly better 40/20/20/20 to stay India-centred and avoid picking the grid's best cell.

## Decision (31 Dec 2026, chosen by Zaid)
- **Live account:** the ETF mix (`STRATEGY = "etf_mix"` in `bot/config.py`). It is checked quarterly and only resized when a holding is more than 25% off target.
- **AI shadow:** the stock AI keeps trading a virtual copy (`state/shadow_ai.json`, starting from the live account as of 31 Dec). It goes back to real paper money only if it beats the ETF mix over a meaningful stretch, and only with Zaid's OK.

## Caveats
- The cost model charges stock-level STT (0.1%) on ETFs. Real ETF costs are lower, so ETF results are slightly pessimistic.
- MON100 can trade at a premium to its NAV when India's overseas-investment limits bind. Yahoo prices include that premium.
- Gold and the Nasdaq both did very well in 2020–26. A fixed mix doesn't depend on timing them, but future returns will differ. Past results don't predict the future.
