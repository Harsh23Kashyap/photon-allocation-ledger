# Photon allocation under phase noise — frozen study protocol

## Question and source boundary

This study extends the allocation question in Eq. (16) of Rahman, Shen and Ozcan, arXiv:2608.04582v1. It is an authored coefficient-model diagnostic, not a trained diffractive-network reproduction or hardware measurement. No scored outputs exist when this protocol is frozen. The allocation formulas and exact Gaussian identity below are analytically known before execution; a positive average effect is not a blind discovery.

Assume a fixed calibrated complex coefficient matrix `F` and input features `exp(2π i p a)`. Changing the photon fractions changes the phase-error covariance, while the nominal coefficient map remains fixed. Real illumination changes may alter coefficients/throughput or require compensation; this assumption needs independent physical validation. We do not equate a dimensionless encoder budget with end-to-end system energy or certify achievable hardware savings.

## Frozen cohort

Six authored matrix families, 32 seeds (7071 through 7102), eight output channels, nine encoder features indexed −4 through +4: **192 matrices**. Each matrix is scaled to spectral norm 0.8. Random generation uses NumPy PCG64. Preserve all full matrices and the first collection.

Families, implemented in this fixed order:

1. `flat`: unit amplitudes and independent uniform phases.
2. `spectral_decay`: amplitudes `(1+abs(p))^−1.5`, independent uniform phases.
3. `shared_anchor`: amplitudes one everywhere except the central feature, multiplied by eight; independent phases.
4. `separate_anchors`: amplitudes one except each output's own feature `(channel mod 9)`, multiplied by eight; independent phases.
5. `cancellation`: same amplitudes as spectral decay; alternating signs plus independent phase jitter uniform in [−0.1,0.1] radians. This is an authored near-cancellation stress, not evidence about trained PSFs.
6. `lognormal`: amplitudes exp(Normal(0,1)), independent uniform phases.

For each seed and family, use a fresh generator with `SeedSequence([seed, family_index])`; draw phases/jitter before amplitudes where applicable. Coefficients are complex128. No selection, training, dropped matrices or post-outcome tuning. Evaluate all **65 equally spaced input arguments** on [−0.5,0.5], endpoints included; sample-grid maxima are not continuous-domain guarantees.

## Three allocations, matched budget and floor

Let `A[k,p] = abs(F[k,p])² / sum_p abs(F[k,p])²`; every row sums to one. All three allocations have beta sum one and beta at least `0.25/9`.

- `uniform`: beta=1/9.
- `mean_sensitivity`: weights `w[p]=mean_k A[k,p]`; minimize sum `w[p]/beta[p]` with the common floor. This is the known mean-normalized linearized-error optimum, not claimed as a new algorithm.
- `channel_envelope`: weights `w[p]=max_k A[k,p]`; allocate with the same square-root/floor rule. It is a heuristic upper-envelope allocation, **not** a minimax optimality claim.

The floored square-root allocation uses beta=max(floor, c*sqrt(w)), with c determined by a deterministic bisection (100 iterations). Stop on invalid/nonfinite fractions or an infeasible floor. Do not optimize policies using exact scored outcomes.

## Noise and outcomes

Dimensionless total photon/phase-estimation budgets N={32,128,512,2048}; gamma=1. Correlation rho={0,0.5}. Covariance `C[p,q] = rho/sqrt(N beta[p] N beta[q])`, with diagonal `1/(N beta[p])` (equicorrelated Gaussian phase errors). This is a controlled Gaussian model. Rho=0 matches the independence assumption; rho=0.5 is an authored stress outside it.

For each input a, define z[p]=F[k,p]exp(2π i p a). Exact expected squared field error is

```
Σ_pq z[p] conj(z[q]) [exp(−(C_pp+C_qq−2C_pq)/2)
                     −exp(−C_pp/2)−exp(−C_qq/2)+1].
```

This follows from the Gaussian characteristic function, includes nonlinear phase bias, and is not Eq. (16)'s small-phase approximation. Divide channel error by that channel's coefficient energy. Report both mean over channels/arguments and worst over all channels/65 arguments. Record the independent small-phase prediction, applicable only at rho=0, as a separate diagnostic. Do not label it a bound on correlated noise.

**Primary comparison:** channel-envelope versus uniform, paired per matrix, worst normalized exact Gaussian MSE at N=512, rho=0. Compute mean relative reduction `(uniform−candidate)/uniform`, gain/loss/tie counts (relative tolerance 1e−10), and a 95% percentile bootstrap interval resampling the 32 seed blocks, stratified by retaining all six families within each sampled seed (10,000 draws; PCG64 seed 20261217). No success threshold is changed after collection; an interval spanning zero is inconclusive. Also report each family's primary result.

**Strong control:** compare channel-envelope with mean-sensitivity on that same primary metric. Secondary results: every budget/correlation pair, mean-channel objective, and individual channel harms. These remain secondary; no cherry-picked default positive example.

## Independent checks and prospective stopping rules

- Implement collection separately from the verifier. Preserve all 192 matrices, allocations, every 4×2×3 condition, all channel/input exact-MSE arrays and summaries.
- Independent verifier reconstructs moments using separate real/imaginary trigonometric Gaussian identities, all saved matrices and allocations; checks every saved array, policies, sums/floors, census and the final summary. Do not import collector functions.
- A separate independent-noise identity must match the covariance expression at rho=0: variance sum `Σ|z|²(1−exp(−v))` plus squared mean bias `|Σ z(exp(−v/2)−1)|²`.
- Registered Monte Carlo sanity check: first seed of each family, all three allocations, N=32 and 512, rho=0 and 0.5, input arguments {−0.5,0,0.5}, 32,768 shared Gaussian draws per condition using seed 120170. Retain sample means and standard errors. This is a sanity check, not a replacement for exact moments or a reason to rerun until a p-value passes. Differences beyond six standard errors plus 1e−10 trigger an investigation and block publication until explained; retain any first failure and correction.
- Stop on missing cases, nonfinite values, materially negative exact MSE (<−1e−12), non-PSD covariance or independent formula disagreement. Tiny roundoff may be clamped only after recording the tolerance.
- Save first outputs before analysis. No rerun solely due to observation timeout. Any error correction is a new named receipt; preserve protocol, code, first outputs and failure.

## Application and claims

Build a photon-budget workbench: inspect a saved coefficient matrix; compare allocations; see average/worst-channel tradeoffs; switch budget/correlation; inspect the channel harmed most; export a source-bound review note. Explain the encoding → noisy phase → linear coefficient map → readout path with an original diagram and finite user-triggered motion. Default view starts with the actual finding and one useful action, not a long report. Full data and derivation are available on demand.

No claim of a new general optical algorithm, measured energy savings, trained-PSF improvement, end-to-end optical simulation, continuous-domain uniform guarantee, author approval or university affiliation. No mail will be sent.
