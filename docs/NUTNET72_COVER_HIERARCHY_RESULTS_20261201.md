# NutNet year-4: hierarchy of realized cover diversity and independent-control-donor transfer

## Verified source and decision
Chen et al. (2025), *Nature Communications* 16:4903, DOI 10.1038/s41467-025-59166-7, Figshare v4 10.6084/m9.figshare.26412295.v4. Actual MD5 and SHA256 verified for original cover file 52508654 and metadata 52508528. The same publication dataset was previously analysed in gesui PR #180. Not independent of that source, and no rediscovery claim for the original paper's diversity losses. New endpoints are the hierarchical Shannon entropy partition and coordinate-disjoint, independent-control-donor prediction. 72 sites on six continents, 70 exact coordinate pairs, 216 paired blocks, 444 plots, 4934 positive year-4 records. All sites have three blocks; 210 blocks one plot per arm, six two plots per arm. The first run stopped on the literal NULL group code; this was retained as UNKNOWN before biological calculation, consistent with the previous source protocol (103 positive records). All native labels retained. No pre-treatment species cover, plot-specific light or biomass available. Cover is not absolute biomass and source taxon labels include genus-level aggregates. Combined NPK plus initial micronutrients, not N-only or light manipulation.

Use plot relative recorded cover, average plots within block arm, blocks within site, equal sites. Native GRASS and GRAMINOID merged; non-legume FORB, LEGUME, WOODY, CACTUS, UNKNOWN distinct. Shannon H_label=H_group+weighted H_within; not assigned FD or a pure evenness metric. 10,000 site and coordinate-cluster bootstrap draws; conditional whole-arm block flips (19,999), Holm over three primary entropy endpoints. These are conditional contrasts on the original recorded cohort, not evidence of probability-sampled sites, pre-treatment change or population-wide effects.

## Main results (NPK minus control)
Shannon entropy nats; cover sums and group cover in original percent-cover units (summed cover can exceed 100); shares proportions; count endpoints recorded native labels. Positive/negative site counts are descriptive.

| Endpoint | Site-equal contrast | 95% site bootstrap | 95% exact-coordinate bootstrap | Positive/negative sites | Holm p (primary only) |
|---|---:|---:|---:|---:|---:|
| total_cover | +10.05352 | +4.96615, +15.09214 | +5.13549, +15.23492 | 50/21 | — |
| richness | -2.10880 | -2.95833, -1.37037 | -2.99524, -1.33571 | 13/54 | — |
| H_label | -0.20303 | -0.27794, -0.12787 | -0.27940, -0.12878 | 19/53 | 0.00015000000000000001 |
| H_group | -0.07169 | -0.11320, -0.02734 | -0.11270, -0.02993 | 20/52 | 0.00025 |
| H_within | -0.13134 | -0.18755, -0.07270 | -0.18938, -0.07500 | 21/51 | 0.00015000000000000001 |
| effective_labels | -1.20074 | -1.75569, -0.71059 | -1.77271, -0.70803 | 21/51 | — |
| effective_groups | -0.14142 | -0.22160, -0.05853 | -0.21861, -0.06355 | 19/53 | — |
| top_share | +0.06238 | +0.03241, +0.09215 | +0.03340, +0.09136 | 47/25 | — |
| graminoid_cover | +8.52051 | +2.94010, +14.11076 | +3.00334, +14.10096 | 51/21 | — |
| graminoid_share | +0.01952 | -0.02185, +0.05959 | -0.01909, +0.05697 | 44/28 | — |
| H_binary | -0.02279 | -0.05773, +0.01456 | -0.05795, +0.01256 | 27/45 | — |
| cover_GRAMINOID | +8.52051 | +2.94010, +14.11076 | +3.00334, +14.10096 | 51/21 | — |
| cover_FORB | +3.04542 | -1.65744, +7.97853 | -1.45474, +7.91260 | 37/35 | — |
| cover_LEGUME | -1.17731 | -3.47014, +1.20370 | -3.44667, +1.23757 | 18/30 | — |
| cover_WOODY | -0.14898 | -2.13387, +1.77955 | -2.19460, +1.79063 | 17/22 | — |
| cover_CACTUS | -0.01389 | -0.04167, +0.00000 | -0.04286, +0.00000 | 0/1 | — |
| cover_UNKNOWN | -0.17222 | -0.56251, +0.12686 | -0.56244, +0.12619 | 4/5 | — |

Average H_label −0.203026 = H_group −0.071690 + weighted H_within −0.131336. Both components decline; native seven-group sensitivity H_group −0.070215, H_within −0.132811. The weighted within term accounts arithmetically for 64.6893% of the signed grand-mean H decline, between group 35.3107%; NOT site-specific shares or causal fractions. In contrast to BioCON's positive weighted within contribution, both levels decline in this broader cover dataset. Different group definitions, duration, measurement and treatments preclude a pooled effect or attribution of the contrast to any one design feature. Mean summed cover increases 10.0535 points, largest label share +6.2382 percentage points, graminoid share only +1.9524 pp (CI spans zero). More cover is not more biomass.

## Weighted within-group accounting
Use block-arm mean group share Q and weighted conditional entropy W. For groups recorded in both arms, symmetric share and conditional-entropy terms; for groups recorded in only one arm use signed support-entry/exit term, never impute undefined conditional entropy.

| Component | Mean difference | 95% site bootstrap |
|---|---:|---:|
| weighted_within_change | -0.13134 | -0.18755, -0.07270 |
| common_share_reweighting | +0.01120 | -0.01800, +0.04011 |
| common_conditional_change | -0.13518 | -0.19123, -0.07728 |
| support_entry_exit | -0.00736 | -0.01587, -0.00059 |

93/216 blocks have group support entry/exit. Thus decline of the weighted within component is mainly associated with lower conditional entropy of groups recorded in both arms, not simply changes in their weights. Conditional entropy includes changes in label richness and relative abundance, and is cover-weighted within arm; not a pure within-group evenness measure. Exact identities verified per block and at aggregate level. No claim of causal mediation, loss of a particular trait or extirpation.

## Conditional prediction using independent contemporaneous controls
For each held-out block, use mean graminoid share of the other two control blocks at the same site. Leave entire exact-coordinate groups out of training (70 folds, 216 test blocks). The relative reweight model fits one theta on training-site share differences only, then predicts binary graminoid/rest entropy differences without fitting entropy coefficients. All outcomes and score baselines frozen before new results. Estimated theta range 0.08, 0.11, 0.16 (log relative multiplier). Fixed OOF coordinate bootstrap intervals omit refit uncertainty; conditional on contemporaneous donor controls at the target site, not pre-treatment or new-site-without-data forecast.

| Prediction target | Reweight vs no change (gain [95%]) | Reweight vs learned constant (gain [95%]) |
|---|---:|---:|
| Graminoid share contrast | -0.742% [-3.658%, 2.193%] | -0.125% [-1.529%, 1.484%] |
| Binary group entropy contrast | 3.112% [0.543%, 5.368%] | 3.378% [-0.371%, 6.728%] |

Binary entropy prediction has a small positive gain versus predicting no change, but not clearly over a training-mean contrast; share prediction has no positive incremental benefit. Binary entropy sign accuracy 59.43% on 212 nonzero blocks (constant 56.60%). This is weak exploratory transfer evidence, not established universal allocation, not evidence that grasses cause observed within-group diversity loss. The simple graminoid/rest model concerns a different, binary response; it does not explain the full six-group hierarchy. No light or site-productivity surrogate used. Original BioCON, DivResource, NPK-D results, 21-claim registry and Evolution RC4 unchanged.

## Provenance
- [Original-data successful run #46542617245](https://github.com/zuizui0223/turnover/actions/runs/46542617245); artifact 15436384509, sha256:382bc1035de55193d6a579608b0080b52cb2b51ac8e89bf1edd5e34fd6a196a3.
- [Frozen protocol](NUTNET72_COVER_HIERARCHY_FROZEN_20261201.md), [aggregate JSON](../results/nutnet72_cover_hierarchy_20261201_v0_1.json).
- Readback verified exact hierarchy, within-term, group-cover identities and source fold counts. Original observation rows not rehosted. First parser failure #46542496055 resolved only as a literal missing group label, no threshold or endpoint change.
