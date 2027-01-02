# Intraday lab — 2027-01-02

60 recorded trading days (2026-10-06 → 2027-01-01). Design = first half, test = second half. ₹10,000 split across up to 5 trades a day, no leverage, Indian intraday costs (see `bot/intraday.py`).

**Verdict:** too little history to decide anything — 60 of the 250 days needed. Numbers below are for watching only.

| Strategy | Design: ₹ P&L · avg/day · t | Test: ₹ P&L · avg/day · t | Trades (all) | Winning days | Worst day |
|---|---|---|---|---|---|
| Opening-range breakout (15 min) | ₹-571 · -0.19% · -2.31 | ₹-216 · -0.07% · -1.11 | 300 | 35% | ₹-99 |
| VWAP reversion (±1% after 10:30) | ₹-506 · -0.17% · -2.37 | ₹-78 · -0.03% · -0.70 | 297 | 42% | ₹-124 |
| Gap fade (>1% gap) | ₹-591 · -0.20% · -1.18 | ₹-443 · -0.15% · -1.49 | 231 | 43% | ₹-360 |
| Gap and go (>1% gap that holds) | ₹+236 · +0.08% · +0.39 | ₹+238 · +0.08% · +0.51 | 153 | 56% | ₹-227 |
| Late-day momentum (≥1% by 14:00) | ₹-253 · -0.08% · -3.07 | ₹-237 · -0.08% · -2.40 | 300 | 28% | ₹-57 |
| NIFTYBEES first-half-hour momentum | ₹-284 · -0.09% · -3.64 | ₹-197 · -0.07% · -3.33 | 34 | 18% | ₹-53 |
| NIFTYBEES opening-range breakout | ₹+5 · +0.00% · +0.02 | ₹-244 · -0.08% · -0.91 | 60 | 43% | ₹-90 |

Intraday trading is where most retail traders lose money: SEBI's 2023 study found about 7 in 10 individual intraday traders lost money in FY2023. Costs and slippage matter more than the signal.
