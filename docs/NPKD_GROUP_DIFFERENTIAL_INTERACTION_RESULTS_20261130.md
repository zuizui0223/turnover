# NPK-D functional-group differential resource interactions: bounded 15-site result

## Decision
Opposing reported-record responses are a candidate hypothesis, not confirmed allocation or compensation. The primary differential log interaction G−F is +8.83% (ratio of interaction multipliers, interval −59.84% to +185.05%). Opposite signs in 11/15 sites are descriptive only, with no calibrated sign-null test. The stricter count-equal 5-site subset changes the joint/control group-response ranking and cannot support population inference. Only 2 sites numerically close all four arms; unconditional biomass allocation remains HOLD.

## Sources and diagnostic resolution
Bondaruk et al. 2025 Nature Ecology & Evolution, DOI 10.1038/s41559-025-02705-8; original author Figshare v1 10.6084/m9.figshare.27249012.v1. CSV 49849152 and XLSX 51469223, original MD5 verified; previous 26-site total interaction and heldout prediction replayed. The public submitted manuscript p.15 describes four sorted group classes measured in g/m². Original authors already reported positive graminoid nutrient response during drought; do not present this as a new discovery.

Original exact string and format-only attempts matched zero records; original identifier diagnostic #46444252758 showed the workbook uses terminal country suffixes (e.g. bange.cn and bange,cn) while the total CSV uses short site_code stems. After predefining a deterministic suffix rule, 25/26 total site stems match uniquely. No arbitrary spelling correction, no guessed plot or block IDs. 429 matched numeric graminoid and 370 forb records; 3 and 18 respectively unresolved keyed records. Literal nd undefined; no zeros imputed. Unknown site labels excluded. 11 sites lack >=3 numeric records per group×arm, leaving 15. This cohort is conditional on recording, and no count/metadata match establishes physical plot pairing.

## Fixed observed-record interaction results
Each site-arm group mean uses reported finite numeric values. Equal-site log contrasts, 10,000 paired site bootstrap draws; intervals describe this selected sample, not within-block randomization or full sampling uncertainty. Difference column is the ratio of group response multipliers minus one, NOT a percentage-point difference in biomass or actual share.

| Contrast | Graminoids | Non-legume forbs | G versus F multiplier | Same-site total |
|---|---:|---:|---:|---:|
| log_interaction | +4.09% [-12.09%, +22.35%] | -4.36% [-59.88%, +132.61%] | +8.83% [-59.84%, +185.05%] | -4.16% [-12.51%, +7.28%] |
| log_nutrient_without_drought | +34.20% [+18.51%, +51.00%] | +12.50% [-32.44%, +79.96%] | +19.29% [-23.20%, +100.29%] | +34.84% [+15.68%, +60.05%] |
| log_nutrient_with_drought | +39.69% [+17.41%, +69.68%] | +7.60% [-46.53%, +90.25%] | +29.82% [-31.86%, +173.97%] | +29.24% [+14.23%, +48.73%] |
| log_drought_without_nutrient | -10.83% [-21.57%, -0.22%] | -24.05% [-57.62%, +12.11%] | +17.40% [-23.46%, +119.05%] | -10.55% [-20.99%, +0.00%] |
| log_drought_with_nutrient | -7.19% [-19.80%, +6.98%] | -27.36% [-59.96%, +14.54%] | +27.77% [-22.61%, +138.11%] | -14.27% [-24.96%, -2.37%] |
| log_joint_vs_control | +24.55% [+2.41%, +52.74%] | -18.28% [-54.12%, +38.53%] | +52.41% [-9.57%, +168.44%] | +15.61% [-4.03%, +40.12%] |

Count-equal 5-site sensitivity: G−F interaction +4.92%; individual G −5.58%, F −10.01%, opposite signs at 4/5. Joint vs control G +0.73%, F +18.66%, G versus F −15.11%, compared to +52.41% in the 15-site cohort. No intervals for n=5, as frozen. Different sample sizes and selected sites preclude attribution to missingness alone.

## Source mass accounting
104 total site×arm contexts; 100 with any matched numeric group records. 34 numerical closure-only arms, 25 pass all predeclared checks, 35 contain unresolved keyed group values, 4 have a group count exceeding total record count. Only 2 sites qualify across all four arms, below the fixed minimum of five. Hence no arithmetic cancellation fraction, share, or group-additive interaction estimates were produced. No direct FD/NDE/CE/SE inference, no claim about shade from drought.

## Provenance
[Original group source analysis #46444453019](https://github.com/zuizui0223/turnover/actions/runs/46444453019) SUCCESS; artifact 15391476692, sha256:8e0cbc1f9570fa825bec57ccc692d265e97bbc9737097f2847d42266f40531a0. [Fixed protocol](NPKD_GROUP_DIFFERENTIAL_INTERACTION_FROZEN_20261130.md); [aggregate JSON](../results/npkd_group_differential_interaction_20261130_v0_1.json). Source-key failures #46443844712 and #46444044719 retained, diagnostic #46444252758. Previous #82 total results and source block HOLD unchanged. No individual raw source rows redistributed.
