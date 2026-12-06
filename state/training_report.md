# Training report — 2026-12-06 10:51 IST

Data 2018-12-04 → 2026-12-04. Training/evaluation years 2021-06-04 → 2025-12-04; **holdout (never used for choices) 2025-12-04 → 2026-12-04**.

Usable factors: base 19, macro 15, sector 4, news 6, world 8, finbert 0

## Decision: kept current model **champion: price+world · P2**

News-exit rule: **off**

## Portfolio backtests (₹10,000, real costs)

| Setup | Train return | Train Sharpe | Holdout return | NIFTY (holdout) | Holdout Sharpe | Holdout max DD | OOS IC |
|---|---|---|---|---|---|---|---|
| champion: price+world · P2 | +197.2% | 1.16 | -4.9% | -1.3% | -0.24 | -17.82% | 0.0617 |
| price+macro · P2 | +96.0% | 0.74 | -8.8% | -1.3% | -0.46 | -18.96% | 0.0665 |
| price+macro · P1 | +98.6% | 0.8 | -10.6% | -1.3% | -0.58 | -18.2% | 0.0655 |
| price+macro+sector · P2 | +85.5% | 0.76 | -15.2% | -1.3% | -0.88 | -19.11% | 0.0593 |

## Walk-forward out-of-sample skill (training years, refit quarterly)

IC = rank correlation between the model's scores and next-month excess returns (0 = no skill; 0.03–0.08 is useful in practice).

| Setup | OOS IC | t-stat | Top-3 picks' excess return / month | Months |
|---|---|---|---|---|
| price+macro · P2 | 0.0665 | 2.72 | +1.92% | 52 |
| price+macro · P1 | 0.0655 | 2.59 | +1.10% | 52 |
| price+macro+sector · P2 | 0.0593 | 2.32 | +1.36% | 52 |
| price+macro+sector · P3 | 0.0590 | 2.44 | +0.87% | 52 |
| price+macro+sector · P1 | 0.0555 | 2.19 | +1.36% | 52 |
| price · P2 | 0.0539 | 2.10 | +1.16% | 52 |
| price · P1 | 0.0529 | 1.99 | +0.57% | 52 |
| price+macro · P3 | 0.0493 | 2.10 | +0.94% | 52 |
| price+sector · P1 | 0.0469 | 1.79 | +0.31% | 52 |
| price+macro+sector+news · P1 | 0.0459 | 1.88 | +1.04% | 52 |
| price+world · P1 | 0.0451 | 1.66 | +0.19% | 52 |
| price+news · P1 | 0.0436 | 1.63 | +1.32% | 52 |
| everything · P1 | 0.0408 | 1.62 | +0.87% | 52 |
| price · P3 | 0.0334 | 1.27 | +0.45% | 52 |

## Factor tests (monthly IC vs next-month excess return)

|t| ≥ 2 is roughly 'statistically significant'. Holdout column shows whether the effect held up in the unseen year.

| Factor | Group | IC (train) | t (train) | % months positive | IC (holdout) |
|---|---|---|---|---|---|
| rel_sector_21 | sector | -0.0483 | -2.08 | 40% | -0.0003 |
| ret_63 | base | -0.0669 | -2.02 | 35% | -0.0487 |
| rank_ret_63 | base | -0.0669 | -2.02 | 35% | -0.0487 |
| tilt_gold | macro | -0.0515 | -1.83 | 46% | 0.0154 |
| rsi_14 | base | -0.0485 | -1.77 | 37% | -0.1104 |
| rel_sector_63 | sector | -0.0490 | -1.75 | 38% | -0.0139 |
| tilt_indiavix | macro | -0.0437 | -1.71 | 31% | -0.0561 |
| rank_sector_mom | sector | -0.0497 | -1.57 | 40% | -0.0719 |
| sector_mom_63 | sector | -0.0497 | -1.57 | 40% | -0.0719 |
| dist_sma50 | base | -0.0475 | -1.53 | 42% | -0.0859 |
| n_tone | news | -0.0312 | -1.45 | 45% | 0.0487 |
| ret_21 | base | -0.0415 | -1.44 | 48% | -0.0514 |
| rank_ret_21 | base | -0.0415 | -1.44 | 48% | -0.0514 |
| drawdown_252 | base | -0.0476 | -1.37 | 37% | -0.0269 |
| n_tone_shock | news | -0.0297 | -1.36 | 41% | 0.0940 |
| rank_n_tone_shock | news | -0.0297 | -1.36 | 41% | 0.0940 |
| rank_vol_21 | base | 0.0301 | 1.19 | 52% | -0.0119 |
| vol_21 | base | 0.0301 | 1.19 | 52% | -0.0119 |
| tilt_spx | macro | 0.0334 | 1.07 | 50% | 0.0123 |
| n_tone_x_attn | news | -0.0216 | -1.05 | 47% | 0.0358 |
| tilt_us10y | macro | -0.0279 | -1.03 | 33% | 0.0519 |
| dist_sma200 | base | -0.0309 | -0.84 | 50% | -0.0430 |
| ret_5 | base | -0.0202 | -0.78 | 42% | -0.0814 |
| vol_63 | base | 0.0222 | 0.78 | 56% | 0.0202 |
| ret_126 | base | -0.0257 | -0.72 | 44% | -0.0319 |
| volume_ratio | base | 0.0202 | 0.70 | 54% | 0.0119 |
| tilt_usdinr | macro | 0.0117 | 0.53 | 52% | -0.0072 |
| rank_mom_12_1 | base | 0.0129 | 0.39 | 52% | -0.0189 |
| mom_12_1 | base | 0.0129 | 0.39 | 52% | -0.0189 |
| n_attn | news | -0.0083 | -0.37 | 43% | -0.0202 |

## News event study (sudden very negative / positive company news with an attention spike)

| Period | Bad-news events | Their next-month excess return | t | Good-news events | Excess | t |
|---|---|---|---|---|---|---|
| Training (tone shock + attention spike) | 223 | 0.02% | 0.02 | 128 | 0.87% | 1.75 |
| Holdout (tone shock + attention spike) | 38 | -1.94% | -2.18 | 29 | 0.79% | 0.71 |
| Training (tone shock alone, monthly) | 79 | -0.74% | -0.96 | 63 | 0.61% | 0.78 |
| Holdout (tone shock alone, monthly) | 22 | 0.28% | 0.21 | 10 | -2.25% | -1.03 |

## World/India news mood vs NIFTY's next month

| News topic (21-day tone z-score) | Correlation | t | Months |
|---|---|---|---|
| w_india_econ_z | -0.078 | -0.62 | 64 |
| w_rbi_z | -0.072 | -0.56 | 64 |
| w_india_mkt_z | -0.153 | -1.22 | 64 |
| w_fed_z | -0.12 | -0.95 | 64 |
| w_oil_z | -0.116 | -0.92 | 64 |
| w_tariff_z | 0.104 | 0.82 | 64 |
| w_conflict_z | -0.153 | -1.22 | 64 |
| w_mood | -0.122 | -0.96 | 64 |

Used as model factors only if the walk-forward tests above favour them; not used for market timing (too few independent months to trust a timing rule).

## Caveats
- The stock list is today's NIFTY 50 (survivorship bias) — real results will likely be lower.
- Several setups were compared; the holdout year is the honest check, and it is only one year.
- GDELT tone is a broad lexicon-based measure of news mood, not a reading of each article.
