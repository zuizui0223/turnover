# NutNet10 fixed ambient foliar nutrient FD and biomass — results (2026-12-09 JST)

## Decision
Actual analysis of the pinned Chen et al. 2024 data succeeded. Site-equal average foliar reference Rao Q declines weakly on all three axes in the qualified cohort; leaf N has the largest mean decline. The N-versus-P and N-versus-K contrasts reverse sign in the fixed high-coverage sensitivity, so preferential nitrogen-axis contraction is NOT robust to the coverage restriction. Total measured aboveground live biomass increases in most sites; joint FD declines in some, increases in others. This is an external field-programme comparison to BioCON, NOT an independent NutNet replication: all 10 exact site codes overlap the prior 72-site source. NPK coaddition, not individual nutrient manipulation; cannot test matching of added nutrient to contracted trait axis. The original Firn factorial #95 remains SOURCE_ACCESS_HOLD.

## Source, QA and support
Figshare v1 DOI 10.6084/m9.figshare.26489773.v1; verified both published MD5 and pinned SHA256. Original 7,028 community taxon records, 773 plot-years, 60 physical plot keys, 10 sites; 892 trait records and 102 original trait taxon strings (all trait treatments). No invalid or zero cover plot-years; reported richness equals number of positive recorded taxon labels in all 773 cases. Each live_mass value is constant across taxon rows within the plot-year. Use once per plot-year, not sum across species. This is total biomass, whereas Q is cover-weighted, not measured species-biomass-weighted Q. Field-measured ambient species means are retrospective site-level references, not certified pretreatment measurements or independent test-block trait observations. Donors other control blocks independently select rosters, not independent trait measurements.

Candidate site/block/year keys: 387. Qualification: donor_cover_below_70=155; qualified=214; zero_test_scored_cover=6; fewer_than_three_common_ambient_taxa=9; two_positive_control_donors_missing=2; paired_positive_cover_missing=1. Primary 214 matched pairs, 87 site-years, all 10 sites; 197 positive-G pairs in 80 site-years support conditional decomposition. Median donor/control/NPK scored cover 86.07%/84.24%/83.54%; actual NPK scored cover can be as low as 1.02%, so results are conditional on fixed scored rosters, not the complete community. Roster median 5.5 taxa (3–8). Sensitivity requires actual capture >=70% in both treatment arms (post-treatment selection, not a causal estimand), 116 pairs, 57 site-years, 9 sites; 112 positive-G pairs. All qualified pairs have paired positive total biomass. Site-equal averaging: equal years per site, eligible blocks equal within year. No population CI or p-values with ten sites.

| Panel | Axis | Control mean Q | NPK mean Q | ΔQ | Relative arm-mean change | Negative sites |
|---|---|---:|---:|---:|---:|---:|
| primary | Leaf N | 0.214373 | 0.194743 | -0.019630 | -9.16% | 6/10 |
| primary | Leaf P | 0.224861 | 0.222123 | -0.002737 | -1.22% | 5/10 |
| primary | Leaf K | 0.199590 | 0.195603 | -0.003988 | -2.00% | 5/10 |
| primary | joint | 0.212941 | 0.204156 | -0.008785 | -4.13% | 6/10 |
| posttreatment_capture_sensitivity | Leaf N | 0.189573 | 0.182755 | -0.006817 | -3.60% | 5/9 |
| posttreatment_capture_sensitivity | Leaf P | 0.214591 | 0.196506 | -0.018086 | -8.43% | 5/9 |
| posttreatment_capture_sensitivity | Leaf K | 0.192061 | 0.178504 | -0.013557 | -7.06% | 5/9 |
| posttreatment_capture_sensitivity | joint | 0.198742 | 0.185922 | -0.012820 | -6.45% | 5/9 |

## Same-case axis contrasts and encounter decomposition
| Panel | ΔQ_N−ΔQ_P | ΔQ_N−ΔQ_K | ΔQ_P−ΔQ_K | Restricted joint ΔQ | Encounter component | Distance component |
|---|---:|---:|---:|---:|---:|---:|
| primary | -0.016893 | -0.015642 | 0.001250 | -0.014828 | -0.011876 | -0.002952 |
| posttreatment_capture_sensitivity | 0.011268 | 0.006740 | -0.004529 | -0.018356 | -0.010892 | -0.007463 |

Primary positive-G support joint decline −0.014828 comprises −0.011876 encounter and −0.002952 conditional distance (80.1% / 19.9% of signed decline; algebra not causal shares). Leaf N distance term −0.009329, P +0.003146, K −0.002673. Mean conditional distance changes by axis do not uniquely identify trait sorting. The primary N−P and N−K point contrasts are negative, but reverse under stricter realized-cover selection. Do not claim that N-specific filtering is reproduced. The sensitivity is a different support and not a stronger causal estimate.

## Biomass and FD on identical cases
| Panel | Site-equal mean log biomass ratio | Geometric ratio minus 1 | Sites with biomass increase | Pairs B up | B up and joint Q down |
|---|---:|---:|---:|---:|---:|
| primary | 0.391181 | 47.87% | 9/10 | 170/214 | 102/170 |
| posttreatment_capture_sensitivity | 0.289637 | 33.59% | 7/9 | 91/116 | 60/91 |

Biomass change is the exponential of the weighted mean of paired log ratios, not arithmetic mean biomass change. Repeated pairs not independent. No evidence of causal FD→B, functional insurance, or stable biomass; source has biomass and cover measured in the same plot-year but not same species-resolved mass vector. This is a descriptive co-occurrence comparison, not a new stability/mediation analysis. Primary joint Q declines in 6/10 sites and total B increases in all six. No general direction across every site. Original paper already analysed nutrient effects on FD and stability; our narrower contribution is fixed-common-roster axis comparison and decomposition. Retain negative and coverage-sensitive results. Independent factorial N versus P specificity still untested, #95 HOLD unchanged; #97 predictive null unchanged.

## Provenance
Source CI #48138002728, manifest and source check saved in PR #98. Analysis CI #48138469353 SUCCESS, job 147733269330; aggregate artifact 16203081239, workflow-reported ZIP SHA256 53811b6dc3709a51240a685ca395d2a3ac40564c587489cf527571d46a2c2652. JSON parsed from actual successful log. No raw data redistributed. Main/RC4 unchanged.
