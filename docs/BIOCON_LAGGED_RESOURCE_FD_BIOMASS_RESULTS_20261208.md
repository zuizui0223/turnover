# BioCON lagged resource FD and biomass downside — results (2026-12-08)

## Decision
Fixed primary strong-support criterion FAILS in all three panels. Nitrogen-residual Q declines in #94, but preceding-year Q_R does not improve held-out next-year biomass downside prediction beyond the fixed baseline containing preceding biomass, year, N, CO2, N×CO2, original guild shares, G and both resource CWMs. Do not equate directional FD contraction with demonstrated loss of biomass insurance. This is a predictive boundary under a fixed model, not evidence that functional diversity cannot affect stability or production. No causal effect is estimated.

## Source, support and validation
Same BioCON 16 sown taxa, 48 physical plots, 24 August years and six original rings; 1,150 valid plot-years. Parent endpoint replay maximum absolute error 1.4210854715202004e-14. Both source resource axes 16/16 fixed positive. Full eligible adjacent-year pairs 1,101 of 1,104 possible; 575 of 576 target transitions in 2010–2021, including 291 positive log downside records. Complete 46-plot sensitivity: 1,058 pairs and 552 target transitions, 282 positive downsides. Each of 72 folds excludes the entire target ring and all transition targets in or after the target year; no other-ring target-year outcomes in fitting. Model standardization is training-only. Fixed ridge penalty 0.05. The resource reference itself was retrospectively compiled from measurements across years (1998–2020); therefore this is conditional retrospective validation, NOT a prospectively available forecast. No climate covariates, drought/event attribution, measured net primary production or independent field replication.

## All prespecified comparisons
Gain = 100 × (1−held-out model MSE / held-out baseline MSE). Percentages below are relative prediction-error reductions, not biomass response percentages. Intervals are descriptive fixed-OOF six-ring stratified bootstrap; overlapping training-fold sign counts are not independent observations.

| Panel | Model comparison | Log downside gain [95% descriptive interval], rings improved | Absolute log change gain | Next log B gain |
|---|---|---|---:|---:|
| full_linear | M0_vs_persistence | 50.741% [48.161, 53.331], 6/6 | 59.656% | 37.696% |
| full_linear | M1_R_vs_M0 | -1.147% [-1.714, -0.520], 0/6 | -0.124% | -1.568% |
| full_linear | M2_I_vs_M0 | 1.003% [0.219, 1.602], 3/6 | -0.498% | 1.618% |
| full_linear | M3_R_I_vs_M0 | 0.356% [-0.350, 0.910], 3/6 | -0.678% | 0.640% |
| full_linear | M4_expected_R_vs_M0 | -1.124% [-1.678, -0.572], 1/6 | -0.013% | -1.710% |
| full_linear | M5_expected_residual_R_vs_M4_expected_R | -0.512% [-0.987, -0.137], 0/6 | 0.053% | -0.356% |
| full_log | M0_vs_persistence | 50.800% [48.276, 53.334], 6/6 | 59.685% | 37.733% |
| full_log | M1_R_vs_M0 | -0.930% [-1.330, -0.503], 0/6 | -0.148% | -1.163% |
| full_log | M2_I_vs_M0 | 0.656% [-0.277, 1.409], 4/6 | -0.601% | 1.380% |
| full_log | M3_R_I_vs_M0 | 0.136% [-0.492, 0.681], 3/6 | -0.769% | 0.647% |
| full_log | M4_expected_R_vs_M0 | -0.904% [-1.246, -0.581], 0/6 | -0.296% | -1.374% |
| full_log | M5_expected_residual_R_vs_M4_expected_R | -0.516% [-1.229, 0.062], 3/6 | -0.096% | -0.555% |
| complete_46_linear | M0_vs_persistence | 51.671% [49.378, 54.009], 6/6 | 59.296% | 39.161% |
| complete_46_linear | M1_R_vs_M0 | -0.911% [-1.280, -0.497], 0/6 | -0.151% | -1.236% |
| complete_46_linear | M2_I_vs_M0 | 1.547% [0.731, 2.434], 4/6 | -0.249% | 1.454% |
| complete_46_linear | M3_R_I_vs_M0 | 0.993% [0.206, 1.829], 3/6 | -0.444% | 0.647% |
| complete_46_linear | M4_expected_R_vs_M0 | -0.799% [-1.182, -0.417], 1/6 | -0.177% | -1.317% |
| complete_46_linear | M5_expected_residual_R_vs_M4_expected_R | -0.475% [-0.857, -0.126], 1/6 | 0.125% | -0.379% |

Full linear primary Q_R: −1.147% [−1.714, −0.520], 0/6 rings improved; Q_R coefficient negative in 69/72 fitted downside models, compatible with an in-sample direction but not incremental held-out utility. Log scaling −0.930% [−1.330, −0.503], 0/6; complete 46 plots −0.911% [−1.280, −0.497], 0/6. Q_R also degrades next-year log B prediction in all three panels (−1.568%, −1.163%, −1.236%); absolute-change gain is uncertain. Q_I provides a small secondary downside gain (+1.003% full linear, +0.656% log, +1.547% complete), but only 3/6 or 4/6 rings improve and log sensitivity interval includes zero; not a new primary or robust generalizable insurance result. Both axes together provide small/uncertain gains, absolute change generally worsens. Within-guild reference expected Q_R worsens downside; actual-minus-expected residual provides no positive downside increment. Full linear downside MSE 0.109112 baseline, 0.110363 with Q_R, 0.108018 with Q_I. Baseline improves relative to persistence (zero downside), a weak comparator for downside/absolute change; do not interpret that improvement as evidence for FD.

## Interpretation and next boundary
The previous #94 and #96 findings distinguish resource-space contraction from biomass redistribution, but this test does not support a predictive bridge from nitrogen-axis FD to next-year biomass loss beyond available compositional state summaries. A negative result can reflect redundancy, limited sample/field support, noise or model assumptions. Controlling preceding biomass and composition may condition on pathways of interest, so this is not a total causal effect. Neither 'FD has no effect' nor 'biomass is equivalent/stable' follows. Preserve the negative result without tuning or replacing the primary. Independent N vs P resource-axis specificity remains untested; Firn #95 workbook not available, access HOLD retained. Zhou 2017 raw plot files unverified; Nash's Field 2026 version lists species biomass and trait files but a matching residual N/P resource axis is not verified. No new independent analysis claimed. Original results and main/RC4 unchanged.

## Provenance
Actual CI #48076636361 SUCCESS, job 147513257803, https://github.com/zuizui0223/turnover/actions/runs/48076636361 . Aggregate artifact 16174282794, workflow-reported SHA256 7ebb4a45b1be0c20202737f9b9dce4ea92245cda0cab37eb8284d2bf517abb37. Permanent JSON parsed from successful run log. No original trait or biomass rows redistributed. Draft/unmerged.
