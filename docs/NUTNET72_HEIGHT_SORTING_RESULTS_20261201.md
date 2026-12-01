# NutNet 72-site: maximum-height rank does not establish transferable within-guild concentration

## Decision
Within externally height-scored rosters fixed using other control blocks, both graminoids and non-legume forbs have lower conditional Shannon entropy and higher largest-label shares after NPK. A consistent shift to tall taxa is not established: graminoid mean rank shift -0.00798, forb +0.05561, both descriptive coordinate-cluster intervals include zero. Adding the predeclared height sorting basis to the donor dominance model has negative out-of-coordinate incremental gain in both groups, with uncertainty spanning zero. No mechanistic mediation, pure trait-effect or whole-community claim. This is a retrospective extension of the same Chen et al. 2025 network dataset, not independent replication of PR #84.

## Source and eligibility
Original Figshare v4 DOI 10.6084/m9.figshare.26412295.v4; 72 sites, 70 exact coordinate groups, 216 original blocks, 444 plots, 4934 positive year-4 records. Prior hierarchy and total-cover/richness contrasts replayed. No original observation rows rehosted. GIFT version 3.1 official API, height trait 1.6.2 in m, biasref=0 and biasderiv=0; 372046 accepted species records and 70231 height records. Of 841 candidate source binomials from graminoids and forbs, 744 exact unique accepted-name matches, 492 unambiguous positive maximum heights. Zero conflicting numeric height values for matched IDs. No synonym/genus imputation, no actual plot height measurement, no assumption that GIFT maxima are error-free or necessarily measured before treatment. Page digests and retrieval UTC recorded in the JSON (versioned but live source). Source cover labels are not all confirmed species. Rank is relative to each donor roster, not absolute height.

For each test block, other two ambient control blocks define eligible roster and prior relative cover. Donor requires ≥2 distinct scored binomials, ≥70% recorded guild cover scored, nonconstant height. Fixed same roster in test control/NPK arms; donor-listed taxon absent from recorded cover contributes zero recorded cover, not confirmed extinction. Roster sum zero in either arm excluded as undefined, so conditional sample selected partly on observed response. All 216 blocks accounted separately for both groups, no outcome-based trait metric selection. No pretreatment baseline in source.

| Group | Eligible blocks | Sites | Exact coordinate groups | Scored labels min/median/max | Donor capture min/median/max |
|---|---:|---:|---:|---:|---:|
| GRAMINOID | 92/216 | 34 | 33 | 2/5/12 | 72.695%/100.000%/100.000% |
| FORB | 81/216 | 33 | 32 | 2/8/22 | 70.000%/97.351%/100.000% |

## Site-equal contrasts
Both groups meet predeclared ≥20 coordinate support. Equal eligible block weighting within site; 10000 exact-coordinate cluster resamples, descriptive intervals, no multiplicity correction for this follow-up. Group-specific cohorts differ and overlap; no formal test of difference between groups. Shannon values nats, shares and ranks 0–1, full/roster cover summed percent-cover units. 
| Group | Endpoint | Mean NPK−control | 95% coordinate bootstrap | Positive/negative sites |
|---|---|---:|---:|---:|
| GRAMINOID | height_rank_CWM | -0.00798 | -0.05694, +0.03552 | 14/19 |
| GRAMINOID | entropy | -0.13750 | -0.25434, -0.02722 | 13/20 |
| GRAMINOID | top_share | +0.07156 | +0.01709, +0.12932 | 22/11 |
| GRAMINOID | tall_half_share | +0.03065 | -0.03994, +0.09898 | 14/19 |
| GRAMINOID | roster_cover_fraction | -0.01198 | -0.06844, +0.04033 | 16/15 |
| GRAMINOID | full_group_cover | +9.21108 | -0.27816, +18.37117 | 24/10 |
| GRAMINOID | scored_roster_cover | +7.39873 | -1.62000, +16.18070 | 22/12 |
| FORB | height_rank_CWM | +0.05561 | -0.01418, +0.12338 | 23/9 |
| FORB | entropy | -0.34451 | -0.47982, -0.20244 | 5/27 |
| FORB | top_share | +0.14246 | +0.06441, +0.21795 | 27/4 |
| FORB | tall_half_share | +0.09060 | -0.00388, +0.18786 | 22/10 |
| FORB | roster_cover_fraction | +0.05505 | -0.02288, +0.14479 | 16/15 |
| FORB | full_group_cover | +3.32020 | -3.26128, +10.16891 | 17/16 |
| FORB | scored_roster_cover | +3.36212 | -2.73234, +9.82639 | 18/14 |

Entropy loss and largest-label share gain survive the donor roster restriction. The height-rank/entropy site correlations are -0.0150 (graminoids) and -0.1913 (forbs), descriptive only. Forb rank contrast positive in 23 of 33 sites, but interval spans zero. The rank results do not exclude height effects, height plasticity, light limitation or other traits.

## Fixed conditional prediction
Within donor-scored roster, p donor relative cover, r height midrank on [0,1]. M0 predicts zero change; M1 fits alpha times (p²/sum p²−p); M2 adds beta times p*(r−sum p*r). Both basis vectors sum to zero; predicted changes need not imply valid absolute probability vectors. Fit training-site equal weighted OLS on changes in recorded within-roster relative cover, hold out every site sharing exact target coordinates. Each eligible site's other control blocks are inputs, not its own test control. This is not a forecast for a site without donor observations, nor a pretreatment prediction. Models use identical response rosters and folds. Fixed OOF error bootstrap, not full refit uncertainty.

| Group | Comparison | Gain | 95% fixed OOF coordinate interval | Sites improved |
|---|---|---:|---:|---:|
| GRAMINOID | dominance_vs_zero | 2.375% | -2.979%, 7.652% | 17/34 |
| GRAMINOID | height_model_vs_zero | 1.764% | -4.532%, 8.062% | 15/34 |
| GRAMINOID | height_increment_vs_dominance | -0.626% | -2.662%, 1.466% | 18/34 |
| FORB | dominance_vs_zero | -1.162% | -2.692%, 0.059% | 13/33 |
| FORB | height_model_vs_zero | -1.675% | -5.327%, 1.379% | 16/33 |
| FORB | height_increment_vs_dominance | -0.507% | -3.978%, 2.347% | 19/33 |

Graminoid height coefficients across overlapping training folds: -0.46524, -0.32585, -0.16207 (min/median/max); forb +0.30800, +0.44501, +0.61503. All grass coefficients negative and all forb positive, but folds overlap and are not independent biological confirmations. Dominance-only alpha is negative in both groups (fold medians -0.6110, -0.1049). This does NOT show that previous dominants biologically decline: donor variation, compositional constraints and regression toward the mean can contribute; the top-share index ignores which taxon is largest. A useful next distinct estimand is the identity of the most abundant taxon before/after treatment comparison, using independent donor and heldout-arm outcomes, not repeating trait searches for positives. Actual longitudinal turnover needs true pretreatment observations.

Relevant prior research: Li et al. 2026, DOI 10.1111/1365-2745.70443, already reports dominance/commonness and compositional contributions in 98 NutNet sites. GIFT documentation: https://biogeomacro.github.io/GIFT/articles/GIFT.html . Thus the specific new test is height information beyond donor dominance with geographic holdout, not the discovery that nutrients change dominant species.

## Provenance
Original-data workflow [#46648333459](https://github.com/zuizui0223/turnover/actions/runs/46648333459) SUCCESS, artifact 15489830490, sha256:115a070892e8184eb923100879f388e49644e12bd8cd7baf8c91ed840a577260. Source commit 0158546369c22edd3330860dc597e6d5472e5873. [Frozen protocol](NUTNET72_HEIGHT_SORTING_FROZEN_20261201.md); [aggregate JSON](../results/nutnet72_height_sorting_20261201_v0_1.json). Aggregate readback checks passed for block coverage, paired rank differences, M2/M1 SSE gain and entropy/top-share intervals. No changes to prior PRs' results, main, or manuscript. All negative and positive outcomes retained.
