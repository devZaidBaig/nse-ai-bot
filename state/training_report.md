# Training report — 2026-11-29 10:50 IST

Data 2018-11-27 → 2026-11-27. Training/evaluation years 2021-05-27 → 2025-11-27; **holdout (never used for choices) 2025-11-27 → 2026-11-27**.

Usable factors: base 19, macro 15, sector 4, news 6, world 8, finbert 0

## Decision: kept current model **champion: price+world · P2**

News-exit rule: **off**

## Portfolio backtests (₹10,000, real costs)

| Setup | Train return | Train Sharpe | Holdout return | NIFTY (holdout) | Holdout Sharpe | Holdout max DD | OOS IC |
|---|---|---|---|---|---|---|---|
| champion: price+world · P2 | +127.2% | 0.95 | +7.7% | -2.3% | 0.54 | -17.83% | 0.0350 |
| price · P2 | +125.5% | 0.95 | +5.5% | -2.3% | 0.39 | -17.04% | 0.0495 |
| price+world · P1 | +66.9% | 0.61 | -8.8% | -2.3% | -0.5 | -23.44% | 0.0398 |
| price+news · P2 | +119.1% | 0.96 | -7.0% | -2.3% | -0.37 | -17.39% | 0.0356 |

## Walk-forward out-of-sample skill (training years, refit quarterly)

IC = rank correlation between the model's scores and next-month excess returns (0 = no skill; 0.03–0.08 is useful in practice).

| Setup | OOS IC | t-stat | Top-3 picks' excess return / month | Months |
|---|---|---|---|---|
| price · P2 | 0.0495 | 1.90 | +0.23% | 52 |
| price+world · P1 | 0.0398 | 1.75 | +0.11% | 52 |
| price+news · P2 | 0.0356 | 1.36 | -0.29% | 52 |
| price+news · P3 | 0.0352 | 1.54 | +0.75% | 52 |
| price+world · P2 | 0.0350 | 1.47 | -0.07% | 52 |
| price+world · P3 | 0.0314 | 1.43 | +0.00% | 52 |
| price+news · P1 | 0.0300 | 1.23 | +0.46% | 52 |
| price · P3 | 0.0251 | 1.07 | +0.45% | 52 |
| price · P1 | 0.0233 | 0.97 | +0.35% | 52 |
| price+macro · P1 | 0.0207 | 0.89 | +0.44% | 52 |
| price+sector · P1 | 0.0129 | 0.53 | -0.10% | 52 |
| price+macro+sector+news · P1 | 0.0109 | 0.45 | -0.45% | 52 |
| price+macro+sector · P1 | 0.0051 | 0.21 | -0.36% | 52 |
| everything · P1 | 0.0017 | 0.07 | -0.20% | 52 |

## Factor tests (monthly IC vs next-month excess return)

|t| ≥ 2 is roughly 'statistically significant'. Holdout column shows whether the effect held up in the unseen year.

| Factor | Group | IC (train) | t (train) | % months positive | IC (holdout) |
|---|---|---|---|---|---|
| ret_63 | base | -0.0611 | -1.96 | 40% | -0.0289 |
| rank_ret_63 | base | -0.0611 | -1.96 | 40% | -0.0289 |
| drawdown_252 | base | -0.0556 | -1.82 | 37% | -0.0210 |
| rel_sector_21 | sector | -0.0403 | -1.66 | 40% | -0.0763 |
| dist_sma50 | base | -0.0477 | -1.65 | 38% | -0.0518 |
| rel_sector_63 | sector | -0.0454 | -1.62 | 42% | -0.0179 |
| vol_21 | base | 0.0379 | 1.57 | 62% | 0.0207 |
| rank_vol_21 | base | 0.0379 | 1.57 | 62% | 0.0207 |
| n_tone | news | -0.0349 | -1.52 | 46% | 0.0137 |
| rsi_14 | base | -0.0425 | -1.47 | 44% | -0.0608 |
| n_tone_shock | news | -0.0303 | -1.38 | 44% | 0.0555 |
| rank_n_tone_shock | news | -0.0303 | -1.38 | 44% | 0.0555 |
| ret_126 | base | -0.0435 | -1.37 | 37% | -0.0168 |
| dist_sma200 | base | -0.0417 | -1.30 | 42% | -0.0206 |
| sector_mom_63 | sector | -0.0347 | -1.11 | 44% | -0.0445 |
| rank_sector_mom | sector | -0.0347 | -1.11 | 44% | -0.0445 |
| vol_63 | base | 0.0322 | 1.08 | 62% | 0.0527 |
| volume_ratio | base | 0.0252 | 0.96 | 56% | 0.0752 |
| tilt_usdinr | macro | -0.0207 | -0.84 | 46% | -0.0275 |
| beta_mkt | macro | 0.0275 | 0.83 | 60% | 0.0848 |
| tilt_indiavix | macro | 0.0215 | 0.82 | 56% | 0.0277 |
| ret_21 | base | -0.0214 | -0.74 | 50% | -0.0841 |
| rank_ret_21 | base | -0.0214 | -0.74 | 50% | -0.0841 |
| tilt_spx | macro | 0.0212 | 0.72 | 48% | -0.0032 |
| mom_12_1 | base | 0.0204 | 0.66 | 58% | -0.0073 |
| rank_mom_12_1 | base | 0.0204 | 0.66 | 58% | -0.0073 |
| tilt_brent | macro | -0.0161 | -0.51 | 44% | -0.0791 |
| ret_10 | base | -0.0075 | -0.28 | 44% | -0.0868 |
| n_tone_x_attn | news | -0.0056 | -0.22 | 57% | 0.0472 |
| tilt_dxy | macro | -0.0060 | -0.21 | 46% | -0.0486 |

## News event study (sudden very negative / positive company news with an attention spike)

| Period | Bad-news events | Their next-month excess return | t | Good-news events | Excess | t |
|---|---|---|---|---|---|---|
| Training (tone shock + attention spike) | 222 | -0.03% | -0.04 | 110 | 1.09% | 1.96 |
| Holdout (tone shock + attention spike) | 38 | -1.94% | -2.18 | 27 | 0.48% | 0.41 |
| Training (tone shock alone, monthly) | 59 | 0.28% | 0.26 | 74 | 0.43% | 0.61 |
| Holdout (tone shock alone, monthly) | 20 | 1.93% | 1.31 | 18 | 0.93% | 0.56 |

## World/India news mood vs NIFTY's next month

| News topic (21-day tone z-score) | Correlation | t | Months |
|---|---|---|---|
| w_india_econ_z | -0.072 | -0.57 | 64 |
| w_rbi_z | 0.057 | 0.45 | 64 |
| w_india_mkt_z | -0.028 | -0.22 | 64 |
| w_fed_z | -0.04 | -0.32 | 64 |
| w_oil_z | -0.07 | -0.55 | 64 |
| w_tariff_z | 0.17 | 1.36 | 64 |
| w_conflict_z | -0.158 | -1.26 | 64 |
| w_mood | -0.029 | -0.23 | 64 |

Used as model factors only if the walk-forward tests above favour them; not used for market timing (too few independent months to trust a timing rule).

## Caveats
- The stock list is today's NIFTY 50 (survivorship bias) — real results will likely be lower.
- Several setups were compared; the holdout year is the honest check, and it is only one year.
- GDELT tone is a broad lexicon-based measure of news mood, not a reading of each article.
