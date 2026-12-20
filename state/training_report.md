# Training report — 2026-12-20 10:51 IST

Data 2018-12-18 → 2026-12-18. Training/evaluation years 2021-06-18 → 2025-12-18; **holdout (never used for choices) 2025-12-18 → 2026-12-18**.

Usable factors: base 19, macro 15, sector 4, news 6, world 8, finbert 0

## Decision: kept current model **champion: price+world · P2**

News-exit rule: **off**

## Portfolio backtests (₹10,000, real costs)

| Setup | Train return | Train Sharpe | Holdout return | NIFTY (holdout) | Holdout Sharpe | Holdout max DD | OOS IC |
|---|---|---|---|---|---|---|---|
| champion: price+world · P2 | +122.3% | 0.93 | +10.5% | -0.3% | 0.66 | -15.7% | 0.0273 |
| price+macro · P1 | +140.1% | 0.99 | -13.4% | -0.3% | -0.86 | -23.91% | 0.0401 |
| price+macro+sector+news · P2 | +320.6% | 1.65 | -9.9% | -0.3% | -0.63 | -17.42% | 0.0371 |
| price+macro · P2 | +190.9% | 1.17 | -0.2% | -0.3% | 0.08 | -20.72% | 0.0355 |

## Walk-forward out-of-sample skill (training years, refit quarterly)

IC = rank correlation between the model's scores and next-month excess returns (0 = no skill; 0.03–0.08 is useful in practice).

| Setup | OOS IC | t-stat | Top-3 picks' excess return / month | Months |
|---|---|---|---|---|
| price+macro · P1 | 0.0401 | 1.80 | +1.19% | 52 |
| price+macro+sector+news · P2 | 0.0371 | 1.53 | +0.89% | 52 |
| price+macro · P2 | 0.0355 | 1.50 | +1.08% | 52 |
| price+news · P1 | 0.0335 | 1.27 | +0.62% | 52 |
| price+macro+sector+news · P1 | 0.0323 | 1.48 | +1.09% | 52 |
| price+news · P2 | 0.0307 | 1.08 | +0.80% | 52 |
| price+macro+sector · P1 | 0.0296 | 1.33 | +0.98% | 52 |
| price+world · P1 | 0.0267 | 1.05 | +0.91% | 52 |
| price · P1 | 0.0245 | 0.95 | +0.62% | 52 |
| price+macro · P3 | 0.0241 | 1.17 | +0.56% | 52 |
| everything · P1 | 0.0192 | 0.80 | +0.30% | 52 |
| price+news · P3 | 0.0186 | 0.74 | +0.31% | 52 |
| price+macro+sector+news · P3 | 0.0167 | 0.72 | +0.21% | 52 |
| price+sector · P1 | -0.0002 | -0.01 | +0.18% | 52 |

## Factor tests (monthly IC vs next-month excess return)

|t| ≥ 2 is roughly 'statistically significant'. Holdout column shows whether the effect held up in the unseen year.

| Factor | Group | IC (train) | t (train) | % months positive | IC (holdout) |
|---|---|---|---|---|---|
| drawdown_252 | base | -0.0694 | -2.43 | 40% | -0.0144 |
| tilt_us10y | macro | 0.0527 | 1.98 | 58% | 0.0267 |
| rel_sector_63 | sector | -0.0376 | -1.80 | 37% | -0.0092 |
| n_tone_x_attn | news | 0.0428 | 1.79 | 59% | -0.0812 |
| rank_ret_63 | base | -0.0523 | -1.73 | 37% | -0.0482 |
| ret_63 | base | -0.0523 | -1.73 | 37% | -0.0482 |
| dist_sma50 | base | -0.0419 | -1.56 | 44% | -0.0413 |
| rank_n_tone_shock | news | 0.0360 | 1.47 | 60% | -0.0228 |
| n_tone_shock | news | 0.0360 | 1.47 | 60% | -0.0228 |
| rel_sector_21 | sector | -0.0304 | -1.42 | 38% | -0.0181 |
| tilt_gold | macro | -0.0344 | -1.37 | 50% | 0.1250 |
| dist_sma200 | base | -0.0424 | -1.36 | 38% | -0.0226 |
| tilt_dxy | macro | 0.0364 | 1.30 | 60% | 0.0016 |
| rsi_14 | base | -0.0323 | -1.23 | 42% | -0.0426 |
| rank_sector_mom | sector | -0.0412 | -1.19 | 46% | -0.0431 |
| sector_mom_63 | sector | -0.0412 | -1.19 | 46% | -0.0431 |
| n_tone | news | 0.0279 | 1.19 | 54% | -0.0479 |
| ret_126 | base | -0.0377 | -1.17 | 38% | 0.0030 |
| tilt_spx | macro | 0.0295 | 1.08 | 60% | 0.0686 |
| tilt_brent | macro | -0.0281 | -0.99 | 46% | 0.0642 |
| n_attn | news | 0.0250 | 0.96 | 58% | -0.0024 |
| ret_21 | base | -0.0210 | -0.81 | 46% | -0.0604 |
| rank_ret_21 | base | -0.0210 | -0.81 | 46% | -0.0604 |
| ret_5 | base | 0.0157 | 0.66 | 58% | -0.1333 |
| vol_63 | base | 0.0101 | 0.33 | 56% | 0.0659 |
| n_tone_21 | news | 0.0063 | 0.25 | 46% | -0.0609 |
| vol_21 | base | 0.0052 | 0.18 | 56% | 0.0123 |
| rank_vol_21 | base | 0.0052 | 0.18 | 56% | 0.0123 |
| mom_12_1 | base | 0.0047 | 0.15 | 50% | -0.0253 |
| rank_mom_12_1 | base | 0.0047 | 0.15 | 50% | -0.0253 |

## News event study (sudden very negative / positive company news with an attention spike)

| Period | Bad-news events | Their next-month excess return | t | Good-news events | Excess | t |
|---|---|---|---|---|---|---|
| Training (tone shock + attention spike) | 220 | 0.03% | 0.04 | 128 | 0.88% | 1.78 |
| Holdout (tone shock + attention spike) | 36 | -2.16% | -2.35 | 29 | 0.79% | 0.71 |
| Training (tone shock alone, monthly) | 82 | 0.61% | 0.74 | 77 | -0.73% | -1.07 |
| Holdout (tone shock alone, monthly) | 13 | 2.09% | 1.53 | 8 | -0.14% | -0.07 |

## World/India news mood vs NIFTY's next month

| News topic (21-day tone z-score) | Correlation | t | Months |
|---|---|---|---|
| w_india_econ_z | -0.107 | -0.85 | 64 |
| w_rbi_z | -0.022 | -0.17 | 64 |
| w_india_mkt_z | -0.01 | -0.08 | 64 |
| w_fed_z | -0.054 | -0.42 | 64 |
| w_oil_z | 0.055 | 0.43 | 64 |
| w_tariff_z | 0.205 | 1.65 | 64 |
| w_conflict_z | -0.023 | -0.18 | 64 |
| w_mood | 0.01 | 0.08 | 64 |

Used as model factors only if the walk-forward tests above favour them; not used for market timing (too few independent months to trust a timing rule).

## Caveats
- The stock list is today's NIFTY 50 (survivorship bias) — real results will likely be lower.
- Several setups were compared; the holdout year is the honest check, and it is only one year.
- GDELT tone is a broad lexicon-based measure of news mood, not a reading of each article.
