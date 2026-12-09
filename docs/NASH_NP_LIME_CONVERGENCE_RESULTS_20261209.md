# Nash's Field: scalar FD equality is not joint trait-space convergence — results (2026-12-09)

## Decision
The fixed primary joint-convergence criterion FAILS despite adequate support. N-treated groups have nearly equal marginal mean leaf-N Rao Q across lime contexts, and hierarchical mean absolute paired Q_N gap is smaller, but full joint N/P trait-distribution distance and scored-species compositional distance are larger on average. These three directions recur in all eight prespecified panels. Do not equate scalar FD equality with functional homogenization. One descriptive post-result diagnostic, not independent replication or causal mechanism.

## Source and QA
Same six-arm cohorts as #100, 1,560 valid harvests, 22 whole-harvest quarantines, 79 external reference species, and common scored rosters. All four #99 and eight #100 panel means and selections replay exactly (max absolute error zero). Primary donor panel: 152 matched parent-pair/years, 8 upper plots, 40 upper-plot-years. Equal parent-pairs within upper-plot/year, equal years within upper plot, equal upper plots. Upper plots nested in only two original replicate blocks; no site-level replication, formal population intervals, or p-values. Actual scored mass capture is sometimes low in the primary, hence retain the >=70% all-six-arm sensitivity (post-treatment selection, not stronger causal identification).
Primary distance is sqrt(2 p'Dq - p'Dp - q'Dq), D Euclidean on fixed normalized log N/P coordinates divided by sqrt(2). Exact weighted marginal W1, CDF-energy identity, identical/disjoint point masses, and same-marginal distinct-joint fixtures passed. Species TV = half L1 of scored-species biomass shares, not whole-community beta diversity. Contemporaneous comparisons across nutrient arms, not temporal trajectories or actual pretreatment measurements. No measured plot-year leaf plasticity, pure pH mediation, or causal FD-to-biomass inference.

## Primary matched comparison
| Metric | Control | N only | P only | N minus control | N change relative to control | N decrease upper plots /8 | N decrease pairs /152 |
|---|---:|---:|---:|---:|---:|---:|---:|
| energy_joint | 0.284287 | 0.309313 | 0.284385 | 0.025026 | 8.80% | 3 | 73 |
| W1_N | 0.130177 | 0.136268 | 0.130353 | 0.006091 | 4.68% | 4 | 74 |
| W1_P | 0.103702 | 0.117598 | 0.096741 | 0.013896 | 13.40% | 3 | 76 |
| TV_species | 0.491183 | 0.544300 | 0.495535 | 0.053117 | 10.81% | 3 | 61 |
| abs_Q_N_gap | 0.075105 | 0.062049 | 0.068812 | -0.013056 | -17.38% | 6 | 79 |
| abs_Q_P_gap | 0.068676 | 0.066232 | 0.072014 | -0.002444 | -3.56% | 5 | 85 |
| abs_Q_joint_gap | 0.068634 | 0.060240 | 0.065946 | -0.008395 | -12.23% | 6 | 83 |
| abs_G_gap | 0.252422 | 0.193193 | 0.205993 | -0.059229 | -23.46% | 7 | 82 |
| abs_CWM_N_gap | 0.114210 | 0.121741 | 0.116775 | 0.007532 | 6.59% | 4 | 78 |
| abs_CWM_P_gap | 0.085904 | 0.095255 | 0.080071 | 0.009351 | 10.89% | 5 | 72 |
| abs_log_B_gap | 0.653947 | 0.693334 | 0.575412 | 0.039386 | 6.02% | 3 | 74 |

Joint energy rises 0.284287→0.309313 (+8.80%); only 3/8 upper plots and 73/152 pairs decrease. Species TV rises 0.491183→0.544300 (+10.81%); only 3/8 upper plots and 61/152 pairs decrease. Absolute Q_N gap shrinks 17.38% (6/8 upper plots, 79/152 pairs); absolute G gap shrinks 23.46% (7/8 upper plots). Both marginal W1 distances rise in primary, but N W1 is near unchanged in high-coverage and post1994 panels. P-only joint-energy change is near zero and support-sensitive; N-minus-P joint distance is positive in all eight panels, a secondary descriptive contrast.

## Mean-gap cancellation
Absolute mean signed Q_N lime gap: 0.042774→0.001204 (−97.18%). Hierarchical mean absolute paired gap: 0.075105→0.062049 (−17.38%). Under N, absolute mean signed gap is only 1.94% of mean absolute paired gap. Opposite signed differences therefore obscure remaining local heterogeneity. This algebra is not a causal share.

## Eight fixed panels
| Panel | n | Δ joint energy | Δ species TV | Δ absolute Q_N gap | Δ absolute G gap | Δ N W1 | Δ P W1 | Negative upper joint energy /8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| donor / all | 152 | 0.025026 | 0.053117 | -0.013056 | -0.059229 | 0.006091 | 0.013896 | 3 |
| donor / high_actual_capture | 80 | 0.024584 | 0.067112 | -0.009579 | -0.044397 | -0.000102 | 0.015717 | 3 |
| donor / no_herbicide | 71 | 0.044029 | 0.075430 | -0.014043 | -0.075945 | 0.011985 | 0.025649 | 3 |
| donor / post1994 | 94 | 0.015527 | 0.046299 | -0.025294 | -0.110256 | -0.000466 | 0.010212 | 4 |
| taxonomy_control_conditioned / all | 153 | 0.044266 | 0.058564 | -0.007429 | -0.040729 | 0.016121 | 0.024807 | 4 |
| taxonomy_control_conditioned / high_actual_capture | 138 | 0.033620 | 0.050079 | -0.010297 | -0.043335 | 0.011335 | 0.016979 | 4 |
| taxonomy_control_conditioned / no_herbicide | 72 | 0.048950 | 0.057836 | -0.003144 | -0.037499 | 0.016037 | 0.028212 | 3 |
| taxonomy_control_conditioned / post1994 | 94 | 0.035917 | 0.042759 | -0.020722 | -0.094617 | 0.010848 | 0.023901 | 3 |

All support gates pass; directional convergence and >=6/8 negative-upper-plot requirements fail. High capture and never-herbicide joint energy changes +0.024584 and +0.044029. Average divergence is not universal or a formal significant effect. Absolute log biomass gap changes sign across panels; no general biomass gap claim or equivalence. #99 asymmetry, #100 lime moderation, #97 predictive null, #95 source HOLD unchanged.

## Next diagnostic
Distinguish displacement of trait distributions from distribution-shape differences, with fixed reference coordinates and independent other-upper-plot controls where appropriate. Avoid mathematically coupled change-on-baseline regression. Test only a frozen diagnostic, not subgroup shopping.

## Provenance
Actual CI #48305573497 SUCCESS, job 148308977042. https://github.com/zuizui0223/turnover/actions/runs/48305573497. Aggregate artifact 16283594884, workflow-reported ZIP SHA256 ae9e79b6517f8b0fb390ca95efe16b90680fb8c1d1ea59fc59d870092e21fa4f. Permanent aggregate JSON parsed from actual successful job log; ZIP not independently retrieved. No raw rows redistributed. Draft, no merge or main/RC4 modification.
