# Photon allocation: an average gain with identifiable failures

This is an authored coefficient-model extension of the photon-allocation question in Eq. (16) of Rahman, Shen and Ozcan's arXiv:2608.04582v1. It is not a reproduction of trained diffractive optical geometries or a physical measurement.

Across the registered 192 matrices, channel-envelope allocation reduced the worst output/input-grid normalized expected field MSE by **25.2369% on average** versus uniform allocation at budget 512 with independent Gaussian phase errors. The seed-block bootstrap interval was **[24.9367%, 25.5342%]**. There were **129 gains, 31 losses and 32 ties**. This interval describes the authored seed-block cohort; it is not a confidence statement about deployed hardware or an unknown population of optical tasks.

The strongest control matters: compared with mean-sensitivity allocation, the envelope heuristic's average relative reduction was only **0.0263%**, with **19 gains, 45 losses and 128 ties**. It therefore does not establish a useful general advantage over that simple control. No minimax-optimality or new-algorithm claim is made.

Family-level primary reductions versus uniform:

| Authored matrix family | Mean relative reduction | Gain / loss / tie |
|---|---:|---:|
| Flat | 0% | 0 / 0 / 32 |
| Spectral decay | 48.0683% | 32 / 0 / 0 |
| Shared anchor | 60.0438% | 32 / 0 / 0 |
| Separate anchors | 4.0236% | 32 / 0 / 0 |
| Cancellation | 47.5542% | 32 / 0 / 0 |
| Lognormal | **−8.2688%** | 1 / 31 / 0 |

The broad average is driven by structured coefficient families. The lognormal family supplies a concrete failure mode. These families were specified before scoring; none were dropped. The application should make the output harmed most easy to inspect, instead of offering a single universal “better allocation” action.

## What was executed and checked

Six families × 32 seeds, eight outputs, nine encoder features, four budgets, two correlation regimes and three allocations: **4,608 conditions** and **2,396,160 channel/input-grid moments**. The full complex Gaussian moment includes bias and nonlinear phase effects. The independent-noise small-phase formula remains a separate diagnostic, not a correlated-noise guarantee.

A separate checker reconstructed every seeded coefficient matrix, checked allocation budgets/floors and the weighted allocation KKT conditions, and rebuilt all moments using real/imaginary Gaussian trigonometric identities. Maximum absolute moment disagreement was **9.992 × 10⁻¹⁶**. All **1,728 registered Monte Carlo channel checks** were within their prospective six-standard-error tolerances. An additional independent analysis check confirmed the primary/strong-control counts, all secondary aggregates and the 10,000-draw seed-block interval.

Collection terminally completed before analysis. The aggregate analyzer was invoked while the already-running independent checker was still computing; its first output was retained, and publication remained gated. The checker subsequently passed without correction, and the separate aggregate checker also passed. This ordering is recorded rather than implying the independent pass preceded the first aggregate read.

## Boundaries that change the interpretation

- The coefficient matrices are authored, not the authors' trained PSFs. No optical propagation optimizer or bench was run.
- The coefficient map is held fixed while allocation changes phase-error covariance. Physical illumination changes can alter coefficients, throughput or calibration, so implementation requires separate validation.
- The Gaussian phase model and correlated-noise stress are assumptions. A dimensionless encoder budget is not an end-to-end energy measurement.
- The worst score is over eight channels and 65 saved input arguments, not a certified supremum over a continuous domain.
- The analytic allocation formulas were known before collection. Their evaluation is a bounded diagnostic, not a blind discovery or a general optical-computing advance.

The practical contribution is a review tool: given this model, compare where an allocation spends budget, which channels benefit, which channel loses, and whether the conclusion survives a change of budget or correlation assumption.
