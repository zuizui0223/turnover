# Nash's Field: location and centered shape of nutrient trait distributions (2026-12-09)

## Decision
Prespecified location-dominance criterion FAILS despite adequate support: 5/8 upper plots positive for the increment in location minus shape, rather than required >=6. Mean N-associated W2 squared divergence, location increment and location-minus-shape increment are positive in all eight fixed panels. Descriptive pattern only; local signs and magnitude sensitive to support. P-only total squared distance response changes sign by panel; P-only centered shape distance increases in all panels. N-minus-P location contrast positive and shape contrast negative in all eight panels.

## Source and QA
Same Nash field, two original replicate blocks, 8 upper plots, 152 donor six-arm pairs, 40 upper-plot-years. Original 1,560 valid harvests and 22 quarantined harvests, 79 fixed external foliar reference taxa. All 20 prior panel mean sets replay exactly. Max marginal error 5.0e-16; primal-dual discrepancy 1.7e-16; partition error 2.3e-16. W2 squared on normalized log N/P coordinates divided by sqrt(2) decomposed exactly into squared mean displacement L and centered shape W2 squared S. Centered energy is a separate nonadditive metric. No raw records exported.

## Main results
N-only minus control: W2² +0.003794 = L +0.003903 + S −0.000109. Location share of signed net increase 102.87%, offset by shape, not causal share. High actual coverage sensitivity: +0.001036 = +0.000618 +0.000418; signed location share 59.62%. Primary P-only minus control: −0.003110 = −0.005258 +0.002148. N location increment includes +0.001067 N coordinate and +0.002836 P coordinate (72.67% of location increment, positive P-coordinate increment in all eight panel means and 6/8 primary upper plots); N coordinate sign changes with high capture. Not measured changes in tissue chemistry.

## Fixed panels: N minus control
Mode | panel | pairs | ΔW2² | ΔL | ΔS | ΔL_P | positive upper plots Δ(L−S) | Δ centered energy
---|---|---:|---:|---:|---:|---:|---:|---:
donor | all | 152.000000 | 0.003794 | 0.003903 | -0.000109 | 0.002836 | 5.000000 | -0.004185
donor | high_actual_capture | 80.000000 | 0.001036 | 0.000618 | 0.000418 | 0.001863 | 4.000000 | -0.001144
donor | no_herbicide | 71.000000 | 0.008194 | 0.008970 | -0.000776 | 0.005899 | 5.000000 | -0.004589
donor | post1994 | 94.000000 | 0.001619 | 0.003668 | -0.002049 | 0.003217 | 5.000000 | -0.018180
taxonomy_control_conditioned | all | 153.000000 | 0.009091 | 0.008557 | 0.000535 | 0.004939 | 7.000000 | 0.007226
taxonomy_control_conditioned | high_actual_capture | 138.000000 | 0.006000 | 0.005986 | 0.000013 | 0.003469 | 6.000000 | 0.004590
taxonomy_control_conditioned | no_herbicide | 72.000000 | 0.010841 | 0.010887 | -0.000046 | 0.006599 | 4.000000 | 0.008317
taxonomy_control_conditioned | post1994 | 94.000000 | 0.007642 | 0.009703 | -0.002061 | 0.005595 | 7.000000 | -0.009146

## Interpretation
Similar scalar FD across lime contexts does not imply similar multivariate trait distributions. N-associated mean separation leads on average, but prespecified local-dominance gate fails. Centered shape and centered energy changes support-dependent. One field; high capture is selected after treatment; external compiled references, not plot-measured plasticity. No causal pH, FD-to-biomass, N:P limitation or global inference. Unequal nutrient doses. Retain earlier nulls and boundaries. Next independent test should distinguish alpha FD from beta trait distributions using BioCON or multisite NutNet with source-specific contrasts.

## Provenance
CI 48308738370 SUCCESS, job 148319920533. Artifact 16286871990, workflow-reported ZIP SHA256 c5979431098e31ce3c5161852c146931bc2844f7f78151417c2a0cc74c2f3caa. Aggregate JSON parsed from successful run log; ZIP not independently retrieved. Draft, no merge.
