# BioCON ambient reference resource-space diversity — results (2026-12-06)

## Source and scope
Actual fixed-source analysis; 48 original 16-sown-species plots, 1998–2021 August, 1,150/1,152 qualified records, all six rings and 144 ring-year nitrogen contrasts. The author-compiled ambient monoculture reference table (Ohlert et al. 2024, DOI 10.1371/journal.pone.0306342) passes all four 16/16 source axes, Git blob 295d760e6cde3102a8e5b4ef325f6ea7d0a8372f. Fixed references shared across all CO2/N/year arms; I_star = residual light proportion and R_star = residual soil nitrate/nitrite, not validated equilibrium resource requirements. SLA and seed-mass secondary references include the original authors' explicit E120 substitutions. No trait timing or independence claim. Original GIFT height source HOLD and EDI source-date HOLD unchanged. Original parent mean replay error 1.4210854715202004e-14.

## Main results
All Q contrasts N enriched minus ambient, using measured biomass weights. Six-ring stratified resampling intervals are descriptive, not population-level inference. All axes range-normalized to [0,1] as frozen; separate normalizations prevent interpretation of cross-axis effect sizes as a comparison in physical units.

| Reference / axis | Q control | Q enriched | Delta Q | Ring interval | Negative rings |
|---|---:|---:|---:|---|---:|
| resource_linear / I_star | 0.217371 | 0.215946 | -0.001425 | [-0.007155, 0.003957] | 4/6 |
| resource_linear / R_star | 0.273905 | 0.198903 | -0.075002 | [-0.091489, -0.056329] | 6/6 |
| resource_linear / joint | 0.245638 | 0.207425 | -0.038213 | [-0.047313, -0.028657] | 6/6 |
| resource_linear / complete_46_plot_joint | 0.246557 | 0.207365 | -0.039192 | [-0.047878, -0.028835] | 6/6 |
| resource_log_sensitivity / I_star | 0.242845 | 0.237106 | -0.005739 | [-0.012560, 0.001082] | 4/6 |
| resource_log_sensitivity / R_star | 0.218703 | 0.164713 | -0.053991 | [-0.065752, -0.040288] | 6/6 |
| resource_log_sensitivity / joint | 0.230774 | 0.200909 | -0.029865 | [-0.037920, -0.022354] | 6/6 |
| resource_log_sensitivity / complete_46_plot_joint | 0.231721 | 0.201041 | -0.030680 | [-0.038323, -0.022943] | 6/6 |
| SLA_seed_secondary / SLA | 0.299581 | 0.318237 | 0.018656 | [0.004989, 0.032323] | 2/6 |
| SLA_seed_secondary / Seed_mass | 0.243577 | 0.218338 | -0.025239 | [-0.031567, -0.019930] | 6/6 |
| SLA_seed_secondary / joint | 0.271579 | 0.268287 | -0.003292 | [-0.011986, 0.005403] | 4/6 |
| SLA_seed_secondary / complete_46_plot_joint | 0.271781 | 0.267245 | -0.004536 | [-0.013171, 0.003905] | 4/6 |

Primary resource joint Q decreases 15.56% relative to the ambient arm mean (0.245638 to 0.207425); nitrogen-residual axis 27.38%, light-residual axis 0.66% with interval crossing zero. Log sensitivity: nitrogen axis 24.69% decline, light-axis interval crosses zero, joint decline in all six rings. Paired R_star minus I_star delta Q -0.073577 [-0.089715,-0.054348] linear, -0.048252 [-0.061195,-0.032957] log. Primary joint complete-46-plot delta Q -0.039192 [-0.047878,-0.028835], six negative rings. Mean total biomass contrast +1.535633 g/m² [+0.34% relative to control]; interval [-35.077438,+31.782695], NOT an equivalence result. For nitrogen-residual Q, 118/144 ring-years decline; 68/74 ring-years with positive total biomass contrast also show Q decline (dependent repeated comparisons, not 74 independent trials). This is realized trait-space change, not evidence that FD causes biomass.

## Accounting and temporal comparison
For primary R_star, delta Q -0.075002 = within-guild -0.012321 + between-guild -0.062680 (83.6% signed decline). In a separate exact accounting, delta Q = encounter -0.003171 + conditional distance -0.071830 (95.8% signed decline). Light axis encounter -0.008250 is opposed by distance +0.006826; primary joint -0.038213 = encounter -0.005711 + distance -0.032502. These arithmetic decompositions are NOT causal proportions. Conditional trait distance is computed from biomass-weighted different-species encounters, with the species reference values fixed; no individual trait plasticity or demonstrated specific resource-use mechanism.
Resource joint early -0.037232 and late -0.039194, paired late-minus-early -0.001962 [-0.017702,+0.015126]; no established strengthening. Secondary SLA +0.018656, seed mass -0.025239, their equal-weight joint -0.003292 [-0.011986,+0.005403]; joint early +0.015625, late -0.022208, difference -0.037832 [-0.050429,-0.025236]. Complete-46-plot joint retains the temporal difference -0.035555 [-0.049441,-0.022105]. Secondary temporal comparison is not a monotonic trend or proof of functional trait timing. No claim that the apparent opposite responses demonstrate a causal light-vs-nitrogen tradeoff.

## Provenance
Initial CI #47639986453 failed at JSON serialization of NumPy bool; output-only fix 5c906d28913bfd65093dca8f0afeedd4916866d4, frozen gates unchanged. Corrected actual CI https://github.com/zuizui0223/turnover/actions/runs/47640051529 SUCCESS, job 146052138222, artifact 15983383174, workflow-reported artifact digest a811d7e4a2ddac69804f0e173a93fe653f7f51cedf26dfe3e97de76322de2732. Permanent JSON is parsed from the successful aggregate log; no raw reference or biomass rows redistributed. Draft, no merge. All parent results unchanged.
