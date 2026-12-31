# Photon Ledger

[Study website](https://harsh23kashyap.github.io/photon-allocation-ledger/)

A workbench for reviewing encoder photon-allocation tradeoffs under a fixed-coefficient Gaussian phase-noise model. It extends a resource-allocation question in Eq. (16) of Rahman, Shen and Ozcan, [*Universal Function Approximation via Diffractive Optical Processors: Physical Limits, Error Bounds, and Learnability*](https://arxiv.org/abs/2608.04582v1).

The application compares where three policies spend a matched budget, which outputs benefit, which lose, and how the answer changes with the photon budget and phase-noise assumption. It uses saved first-run moments and exports the selected coefficients, allocations, curves, assumptions and a local review note.

## Finding

The registered channel-envelope policy reduced the worst output/input-grid normalized expected field error by **25.24% on average versus uniform allocation**, with **129 gains, 31 losses and 32 ties** across 192 authored matrices. The seed-block bootstrap interval was [24.94%, 25.53%]. The structured families drive this average; the lognormal family worsens by 8.27% on average.

Against the stronger mean-sensitivity allocation, the average relative advantage is only **0.0263%**, with 19 gains, 45 losses and 128 ties. This does not establish a general useful improvement over that simple control. The channel-envelope policy is a heuristic, not a minimax optimum or a new general optical algorithm.

Read [FINDINGS.md](FINDINGS.md) for the complete result and its limits, and [STUDY_PROTOCOL.md](STUDY_PROTOCOL.md) for the frozen cohort and analysis. The default example is the first lognormal seed, deliberately selected to make a failure inspectable; it is not representative or the best-performing case.

## What was actually run

- Six authored coefficient families, 32 seeds, eight outputs and nine input Fourier features: **192 matrices**.
- Four encoder budgets, two correlation regimes and three allocations: **4,608 conditions**.
- All eight outputs at 65 input arguments: **2,396,160 exact Gaussian expected-error moments**, evaluated numerically in complex128. “Exact” refers to the closed-form Gaussian expectation, not exact rational arithmetic or zero numerical rounding.
- Separate real/imaginary trigonometric reconstruction, complete seeded-input reconstruction and allocation KKT checks. Maximum moment disagreement: 9.992×10⁻¹⁶.
- All **1,728 registered Monte Carlo channel checks** passed the prospective tolerance. A separate aggregate checker verified the comparisons and seed-block interval.

The matrices are authored. No trained optical geometry, propagation optimizer, fabrication or optical bench was run. The fixed coefficient map under changing allocation is an explicit calibration assumption; it is not a demonstrated illumination change. The dimensionless encoder budget does not measure whole-system energy. The correlated-noise case is an authored stress outside the source equation's independence assumption. The worst score is over the saved input grid, not a continuous-domain supremum certificate.

## Run locally

Python uses the pinned NumPy dependency; the static application has no runtime framework or remote font dependency. Node is needed only for syntax checks.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python research/verify_release.py
node --check site/app.mjs
python3 scripts/build_site.py
python3 -m http.server 4805 --directory _site
```

The complete saved evidence is in `results/first/`, with independent receipts and the first aggregate in `results/`. Each case projection loads on demand; the application does not fetch all 49 MB of projected data at startup.

For an independent recheck, `research/check.py` reconstructs the full cohort and all expected-error arrays without importing the collector. `research/check_analysis.py` independently reconstructs the registered aggregates. Both use create-once receipt paths: preserve the supplied receipts before deliberately running an additional check into a separate checkout. `research/collect.py` also refuses to overwrite the first collection. The original first-run bodies and scientific sources are hash-sealed in `science-seals.json`.

## Interface checks and remaining gaps

Native checks covered all 192 matrix views, every family filter, all budget/noise combinations, all eight output controls, search and empty recovery, note persistence and clear/undo, actual exported values, editor Cancel recovery, phone and tablet layouts, 200% page-text reflow, offscreen trace stop, checksum failure and missing-case Retry. The actual exported 1,560 selected moments and allocations match the saved case. All 193 projected JSON bodies are hash-bound and independently compared with the underlying arrays.

Spoken screen-reader, OS-level reduced-motion, the complete rich-text formatting suite and exhaustive interaction-state contrast checks remain unperformed. Passing the listed checks does not establish full accessibility conformance.

## Attribution

Source paper: Md Sadman Sakib Rahman, Che-Yung Shen and Aydogan Ozcan (2026). The source PDF, figures and trained optical results are not redistributed as our own evidence. Diagrams in the application are drawn from this study's saved data. Locally bundled Newsreader and Source Sans 3 fonts retain their OFL notices under `site/fonts/`. This independent project implies no university affiliation or author endorsement.
