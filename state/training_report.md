# Training report — 2026-12-13 10:51 IST

Data 2018-12-11 → 2026-12-11. Training/evaluation years 2021-06-11 → 2025-12-11; **holdout (never used for choices) 2025-12-11 → 2026-12-11**.

Usable factors: base 19, macro 15, sector 4, news 6, world 8, finbert 0

## Decision: kept current model **champion: price+world · P2**

News-exit rule: **off**

## Portfolio backtests (₹10,000, real costs)

| Setup | Train return | Train Sharpe | Holdout return | NIFTY (holdout) | Holdout Sharpe | Holdout max DD | OOS IC |
|---|---|---|---|---|---|---|---|
| champion: price+world · P2 | +96.7% | 0.79 | +5.9% | +0.1% | 0.45 | -13.59% | 0.0264 |
| price+macro · P2 | +130.1% | 0.93 | -1.9% | +0.1% | -0.02 | -18.66% | 0.0453 |
| price+macro+sector · P2 | +235.2% | 1.36 | -14.5% | +0.1% | -0.92 | -19.83% | 0.0409 |
| price+macro+sector · P1 | +121.4% | 0.97 | -18.1% | +0.1% | -1.32 | -20.96% | 0.0404 |

## Walk-forward out-of-sample skill (training years, refit quarterly)

IC = rank correlation between the model's scores and next-month excess returns (0 = no skill; 0.03–0.08 is useful in practice).

| Setup | OOS IC | t-stat | Top-3 picks' excess return / month | Months |
|---|---|---|---|---|
| price+macro · P2 | 0.0453 | 2.07 | +1.48% | 52 |
| price+macro+sector · P2 | 0.0409 | 1.71 | +1.17% | 52 |
| price+macro+sector · P1 | 0.0404 | 1.63 | +0.64% | 52 |
| price+macro · P1 | 0.0400 | 1.81 | +0.97% | 52 |
| price+macro · P3 | 0.0366 | 1.69 | +0.02% | 52 |
| price+macro+sector · P3 | 0.0342 | 1.40 | +0.81% | 52 |
| price+macro+sector+news · P1 | 0.0314 | 1.36 | +0.88% | 52 |
| price+macro+sector+news · P3 | 0.0313 | 1.23 | +1.35% | 52 |
| price+macro+sector+news · P2 | 0.0299 | 1.31 | +1.31% | 52 |
| price · P1 | 0.0282 | 1.11 | +1.31% | 52 |
| price+world · P1 | 0.0241 | 0.92 | +1.11% | 52 |
| everything · P1 | 0.0228 | 0.95 | +0.82% | 52 |
| price+news · P1 | 0.0216 | 0.88 | +1.58% | 52 |
| price+sector · P1 | 0.0070 | 0.27 | +0.31% | 52 |

## Factor tests (monthly IC vs next-month excess return)

|t| ≥ 2 is roughly 'statistically significant'. Holdout column shows whether the effect held up in the unseen year.

| Factor | Group | IC (train) | t (train) | % months positive | IC (holdout) |
|---|---|---|---|---|---|
| tilt_usdinr | macro | 0.0463 | 2.42 | 63% | -0.0628 |
| dist_sma50 | base | -0.0624 | -2.33 | 38% | 0.0009 |
| drawdown_252 | base | -0.0664 | -2.33 | 37% | -0.0116 |
| rel_sector_21 | sector | -0.0431 | -2.14 | 40% | 0.0044 |
| rsi_14 | base | -0.0457 | -1.75 | 40% | 0.0368 |
| ret_10 | base | -0.0449 | -1.70 | 46% | 0.0169 |
| tilt_brent | macro | -0.0485 | -1.60 | 46% | -0.0055 |
| ret_63 | base | -0.0489 | -1.59 | 38% | 0.0007 |
| rank_ret_63 | base | -0.0489 | -1.59 | 38% | 0.0007 |
| rel_sector_63 | sector | -0.0373 | -1.51 | 42% | 0.0251 |
| rank_n_tone_shock | news | 0.0299 | 1.33 | 63% | 0.0903 |
| n_tone_shock | news | 0.0299 | 1.33 | 63% | 0.0903 |
| rank_sector_mom | sector | -0.0359 | -1.17 | 38% | -0.0136 |
| sector_mom_63 | sector | -0.0359 | -1.17 | 38% | -0.0136 |
| ret_126 | base | -0.0391 | -1.16 | 46% | -0.0473 |
| dist_sma200 | base | -0.0394 | -1.15 | 44% | -0.0137 |
| ret_21 | base | -0.0285 | -1.05 | 50% | -0.0327 |
| rank_ret_21 | base | -0.0285 | -1.05 | 50% | -0.0327 |
| tilt_dxy | macro | -0.0258 | -1.00 | 44% | -0.0718 |
| vol_21 | base | 0.0251 | 0.91 | 56% | 0.0503 |
| rank_vol_21 | base | 0.0251 | 0.91 | 56% | 0.0503 |
| volume_ratio | base | -0.0185 | -0.91 | 48% | 0.0748 |
| tilt_gold | macro | -0.0243 | -0.87 | 44% | 0.0877 |
| vol_63 | base | 0.0243 | 0.77 | 54% | 0.0409 |
| ret_5 | base | -0.0177 | -0.77 | 44% | 0.0592 |
| n_tone | news | 0.0175 | 0.73 | 57% | 0.0473 |
| n_attn | news | -0.0117 | -0.60 | 41% | 0.0653 |
| n_tone_x_attn | news | -0.0128 | -0.50 | 46% | 0.0955 |
| mom_12_1 | base | 0.0153 | 0.46 | 50% | -0.0637 |
| rank_mom_12_1 | base | 0.0153 | 0.46 | 50% | -0.0637 |

## News event study (sudden very negative / positive company news with an attention spike)

| Period | Bad-news events | Their next-month excess return | t | Good-news events | Excess | t |
|---|---|---|---|---|---|---|
| Training (tone shock + attention spike) | 221 | 0.01% | 0.02 | 127 | 0.89% | 1.8 |
| Holdout (tone shock + attention spike) | 38 | -1.94% | -2.18 | 29 | 0.79% | 0.71 |
| Training (tone shock alone, monthly) | 72 | 0.08% | 0.1 | 68 | 1.0% | 1.21 |
| Holdout (tone shock alone, monthly) | 21 | 1.66% | 1.43 | 4 | -1.87% | -0.96 |

## World/India news mood vs NIFTY's next month

| News topic (21-day tone z-score) | Correlation | t | Months |
|---|---|---|---|
| w_india_econ_z | -0.028 | -0.22 | 64 |
| w_rbi_z | -0.103 | -0.81 | 64 |
| w_india_mkt_z | -0.127 | -1.01 | 64 |
| w_fed_z | -0.092 | -0.73 | 64 |
| w_oil_z | -0.03 | -0.24 | 64 |
| w_tariff_z | 0.164 | 1.31 | 64 |
| w_conflict_z | -0.093 | -0.73 | 64 |
| w_mood | -0.064 | -0.51 | 64 |

Used as model factors only if the walk-forward tests above favour them; not used for market timing (too few independent months to trust a timing rule).

## Caveats
- The stock list is today's NIFTY 50 (survivorship bias) — real results will likely be lower.
- Several setups were compared; the holdout year is the honest check, and it is only one year.
- GDELT tone is a broad lexicon-based measure of news mood, not a reading of each article.
