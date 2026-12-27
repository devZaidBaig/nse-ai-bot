# Training report — 2026-12-27 10:49 IST

Data 2018-12-24 → 2026-12-24. Training/evaluation years 2021-06-24 → 2025-12-24; **holdout (never used for choices) 2025-12-24 → 2026-12-24**.

Usable factors: base 19, macro 15, sector 4, news 6, world 8, finbert 0

## Decision: ✅ promoted **price · P2**

News-exit rule: **off**

## Portfolio backtests (₹10,000, real costs)

| Setup | Train return | Train Sharpe | Holdout return | NIFTY (holdout) | Holdout Sharpe | Holdout max DD | OOS IC |
|---|---|---|---|---|---|---|---|
| champion: price+world · P2 | +122.4% | 0.94 | -1.6% | -3.3% | -0.01 | -17.87% | 0.0195 |
| price · P2 | +164.5% | 1.11 | +6.1% | -3.3% | 0.41 | -16.41% | 0.0306 |
| price+world · P2 | +122.4% | 0.94 | -1.6% | -3.3% | -0.01 | -17.87% | 0.0195 |
| price · P1 | +48.0% | 0.49 | -6.7% | -3.3% | -0.33 | -17.53% | 0.0185 |

## Walk-forward out-of-sample skill (training years, refit quarterly)

IC = rank correlation between the model's scores and next-month excess returns (0 = no skill; 0.03–0.08 is useful in practice).

| Setup | OOS IC | t-stat | Top-3 picks' excess return / month | Months |
|---|---|---|---|---|
| price · P2 | 0.0306 | 1.16 | -0.34% | 52 |
| price+world · P2 | 0.0195 | 0.74 | +0.15% | 52 |
| price · P1 | 0.0185 | 0.70 | -0.04% | 52 |
| price+world · P1 | 0.0153 | 0.60 | -0.08% | 52 |
| price+macro+sector · P1 | 0.0145 | 0.70 | -0.10% | 52 |
| price+sector · P1 | 0.0135 | 0.51 | -0.16% | 52 |
| price+news · P1 | 0.0109 | 0.48 | -0.11% | 52 |
| price+macro+sector+news · P1 | 0.0082 | 0.36 | +0.68% | 52 |
| price+macro+sector · P2 | 0.0069 | 0.28 | -0.48% | 52 |
| price+macro · P1 | 0.0048 | 0.21 | +0.23% | 52 |
| price+macro+sector · P3 | 0.0040 | 0.19 | +0.32% | 52 |
| price · P3 | 0.0008 | 0.04 | -0.38% | 52 |
| price+world · P3 | 0.0005 | 0.02 | +0.42% | 52 |
| everything · P1 | -0.0185 | -0.75 | +0.39% | 52 |

## Factor tests (monthly IC vs next-month excess return)

|t| ≥ 2 is roughly 'statistically significant'. Holdout column shows whether the effect held up in the unseen year.

| Factor | Group | IC (train) | t (train) | % months positive | IC (holdout) |
|---|---|---|---|---|---|
| drawdown_252 | base | -0.0593 | -2.04 | 40% | -0.0409 |
| rel_sector_63 | sector | -0.0390 | -1.58 | 40% | -0.0340 |
| rank_ret_63 | base | -0.0471 | -1.49 | 42% | -0.0614 |
| ret_63 | base | -0.0471 | -1.49 | 42% | -0.0614 |
| ret_126 | base | -0.0421 | -1.32 | 38% | -0.0545 |
| rank_vol_21 | base | 0.0313 | 1.24 | 52% | -0.0290 |
| vol_21 | base | 0.0313 | 1.24 | 52% | -0.0290 |
| vol_63 | base | 0.0345 | 1.24 | 60% | 0.0355 |
| n_tone_shock | news | 0.0267 | 1.13 | 52% | -0.0051 |
| rank_n_tone_shock | news | 0.0267 | 1.13 | 52% | -0.0051 |
| tilt_brent | macro | -0.0373 | -1.10 | 42% | -0.0489 |
| dist_sma200 | base | -0.0316 | -0.98 | 38% | -0.0523 |
| ret_10 | base | 0.0215 | 0.88 | 58% | -0.0990 |
| rel_sector_21 | sector | -0.0191 | -0.85 | 42% | -0.0502 |
| beta_mkt | macro | 0.0246 | 0.75 | 62% | 0.0615 |
| tilt_gold | macro | 0.0201 | 0.73 | 56% | 0.0234 |
| sector_mom_63 | sector | -0.0232 | -0.70 | 48% | -0.0723 |
| rank_sector_mom | sector | -0.0232 | -0.70 | 48% | -0.0723 |
| n_tone | news | 0.0170 | 0.64 | 48% | -0.0443 |
| tilt_us10y | macro | -0.0153 | -0.58 | 38% | -0.0946 |
| n_tone_x_attn | news | 0.0142 | 0.56 | 51% | -0.0533 |
| tilt_spx | macro | 0.0171 | 0.54 | 56% | -0.0059 |
| tilt_indiavix | macro | -0.0133 | -0.53 | 50% | 0.0194 |
| dist_sma50 | base | -0.0134 | -0.49 | 48% | -0.0698 |
| volume_ratio | base | 0.0100 | 0.49 | 52% | 0.0549 |
| tilt_usdinr | macro | -0.0103 | -0.46 | 48% | -0.0703 |
| rank_mom_12_1 | base | 0.0134 | 0.43 | 48% | -0.0117 |
| mom_12_1 | base | 0.0134 | 0.43 | 48% | -0.0117 |
| rsi_14 | base | -0.0093 | -0.36 | 50% | -0.0572 |
| tilt_dxy | macro | 0.0094 | 0.34 | 52% | -0.0591 |

## News event study (sudden very negative / positive company news with an attention spike)

| Period | Bad-news events | Their next-month excess return | t | Good-news events | Excess | t |
|---|---|---|---|---|---|---|
| Training (tone shock + attention spike) | 219 | 0.02% | 0.04 | 127 | 0.83% | 1.68 |
| Holdout (tone shock + attention spike) | 34 | -2.02% | -2.09 | 29 | 0.79% | 0.71 |
| Training (tone shock alone, monthly) | 63 | -0.64% | -0.52 | 72 | 0.36% | 0.58 |
| Holdout (tone shock alone, monthly) | 7 | 2.37% | 1.77 | 14 | 2.92% | 1.13 |

## World/India news mood vs NIFTY's next month

| News topic (21-day tone z-score) | Correlation | t | Months |
|---|---|---|---|
| w_india_econ_z | -0.099 | -0.78 | 64 |
| w_rbi_z | 0.097 | 0.77 | 64 |
| w_india_mkt_z | 0.058 | 0.46 | 64 |
| w_fed_z | -0.024 | -0.19 | 64 |
| w_oil_z | -0.011 | -0.09 | 64 |
| w_tariff_z | 0.163 | 1.3 | 64 |
| w_conflict_z | -0.218 | -1.76 | 64 |
| w_mood | -0.008 | -0.07 | 64 |

Used as model factors only if the walk-forward tests above favour them; not used for market timing (too few independent months to trust a timing rule).

## Caveats
- The stock list is today's NIFTY 50 (survivorship bias) — real results will likely be lower.
- Several setups were compared; the holdout year is the honest check, and it is only one year.
- GDELT tone is a broad lexicon-based measure of news mood, not a reading of each article.
