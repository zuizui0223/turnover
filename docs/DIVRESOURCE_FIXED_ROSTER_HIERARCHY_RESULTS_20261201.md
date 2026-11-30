# DivResource fixed-roster realized biomass hierarchy: resource-context boundary

## Decision
The original BioCON finding (large opposing functional-group mass responses and a decline in among-group entropy despite a small mean total biomass contrast) is not universal under resource enrichment. In a different field programme, DivResource, the fixed four-species mixtures show positive total biomass contrasts in all four pool×shade cells, but both species and functional-group Shannon entropy change in opposite directions depending on shade. Under shade, the secondary mixed-group two-species cohort shows a near-cancelled net biomass contrast and negative species/functional-group entropy contrasts in both original disjoint pools. This is a qualified conceptual comparison, not an identical treatment replication, new independent field programme relative to our earlier DivResource reanalyses, or a macro-scale result.

## Original sources and design
Siebenkäs, Schumacher & Roscher (2016), PLOS ONE, 10.1371/journal.pone.0158110. Same original S5/S6 as PR #80; SHA-256 pinned in source adapter, all 96 source-plot species-sum checks and 64 NE accounting checks pass at original printed precision. Previously fitted B/NDE pool-transfer scores replay exactly within 1e-10. Original authors already analyzed resource effects; no claim to rediscover those effects. Source annual sown-species dry biomass in g/m², actual group assignments grass/forb. Fertilization here is the original nutrient treatment, not BioCON N-only enrichment. One field experiment, two nonoverlapping four-species pools, each two grasses and two forbs (one short/tall per group). Shade was applied at the physical block level. No root trait or measured light-use competition mechanism in this analysis.

Primary: 16 four-species plots, two replicates per pool×shade×fertilizer, exactly the same four sown taxa across fertilizer treatments within each pool. Secondary: 48 original two-species plots, 24 matched roster×shade fertilizer contrasts, one plot per arm and combination. No plot-pair randomization assumption beyond the source design, no across-field CI or p-values. Means of plot responses; fertilizer-minus-control within matched sown roster and shade, then strata equally weighted. Equal-pool summary is descriptive. No species absences imputed, no sample selection on effect direction. Entropies in natural log nats.

## Primary: fixed four-species communities
| Pool | Shade (0/1) | Δ total mass | Δ grass | Δ forb | Δ species H | Δ group H | Δ weighted within H | Mean grass share (%) before → after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | 187.90 | 296.75 | -108.85 | 0.2819 | 0.3320 | -0.0501 | 13.59 → 47.86 |
| A | 1 | 98.00 | 187.30 | -89.30 | -0.4451 | -0.4508 | 0.0057 | 69.66 → 97.11 |
| B | 0 | 504.50 | 222.30 | 282.20 | 0.3342 | 0.2441 | 0.0901 | 63.03 → 51.26 |
| B | 1 | 292.40 | 451.80 | -159.40 | -0.7773 | -0.5775 | -0.1998 | 64.45 → 98.70 |

Unshaded pooled ΔB +346.20, ΔH_species +0.30805 = ΔH_group +0.28804 + ΔH_within +0.02001. Shaded pooled ΔB +195.20, ΔH_species −0.61118 = ΔH_group −0.51414 + ΔH_within −0.09704. Both pools change entropy sign. Mean grass share moves toward 50% without shade in both pools (the initial directions differ) and toward near-total grass dominance with shade (both pool means exceed 97%). The mean of plot shares is not the ratio of mean masses. Across all four cells: ΔB +270.70, grass +289.5375, forb −18.8375; H_species −0.15157, H_group −0.11305, H_within −0.03851. This is not a universal concentration-under-fertilization result because the unshaded contrast is positive.

## Secondary: all two-species mixture strata
| Pool | Shade | Roster type | Matched strata | Δ B | Δ grass | Δ forb | Δ species H | Δ group H | Δ weighted within H |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0 | mixed_group | 4 | 418.90 | 330.70 | 88.20 | -0.1828 | -0.1828 | 0.0000 |
| A | 0 | single_group | 2 | 486.10 | 472.70 | 13.40 | -0.2166 | -0.0000 | -0.2166 |
| A | 1 | mixed_group | 4 | 12.55 | 64.48 | -51.92 | -0.1949 | -0.1949 | 0.0000 |
| A | 1 | single_group | 2 | -109.70 | -51.35 | -58.35 | -0.2232 | 0.0000 | -0.2232 |
| B | 0 | mixed_group | 4 | 601.40 | 415.17 | 186.22 | -0.0788 | -0.0788 | 0.0000 |
| B | 0 | single_group | 2 | 555.15 | 312.80 | 242.35 | -0.0310 | 0.0000 | -0.0310 |
| B | 1 | mixed_group | 4 | -1.30 | 171.00 | -172.30 | -0.0905 | -0.0905 | 0.0000 |
| B | 1 | single_group | 2 | 8.25 | 128.35 | -120.10 | 0.1348 | -0.0000 | 0.1348 |

The original two-species cross-group mixtures have exactly one grass and one forb, so H_species=H_group by definition and H_within=0. Single-group mixtures have structural H_group=0, not an empirical demonstration that among-group diversity fails to change. The four-species shade sign reversal does not generalize to cross-group pairs: both pools' mean entropy contrasts are negative with and without shade. Different richness levels have different original combinations and replication; do not infer a pure richness moderation effect.

In the eight shaded grass-forb roster×pool strata (16 original physical mixture plots), the equal-pool fertilizer contrast averages grass +117.7375, forb -112.1125, total +5.6250 g/m², group entropy -0.14267 nats. The positive grass and negative forb changes occur in both pool-level means, not necessarily all eight individual pairs. 97.553% of the absolute sum of the two signed **grand-mean** group mass contrasts cancels in the signed net sum; not mean per-stratum cancellation or direct evidence of active compensatory interactions. Without shade, the same cross-group roster class gives total +510.15, grass +372.94, forb +137.21 and group H −0.13079. This is a useful qualitative boundary for BioCON: allocation changes and total productivity need not track one another, and the expression of those changes depends on resource context and starting group balance. Not an equivalence test for total biomass, not evidence that shade measures belowground processes, and not a causal FD-only effect.

## Next evidence need
The publicly described Park Grass species composition data (Perryman et al., 2021, doi:10.23637/rpg5-species_1991-2000-01) and first-cut yield data (Perryman et al., 2026, doi:10.23637/rpg5-PGYields19652024-2) are an independent long-term field candidate. The former reports dry-mass proportions from pre-first-cut quadrats and the latter whole-subplot harvested hay yields. They are NOT currently downloaded, joined, or analysed; multiplying matched annual yield by proportions would estimate composition-scaled harvest mass, not same-sample measured species mass. Original source access/plot-year/treatment identity and nutrient/liming comparability must be verified. The 15-experiment synthesis He et al. (2024), 10.1038/s42003-024-05999-9, already found opposing CE and SE changes; original species-yield records are distributed among sources or by request. Do not count its 15 studies as analysed here. Macro-scale confirmation remains open.

## Provenance
[Actual source run #46525762904](https://github.com/zuizui0223/turnover/actions/runs/46525762904) SUCCESS; artifact 15430585660, sha256:62ed80a6c773e9dcbc91b816165a83ff5bfa91469c342aae7db144b1605b0e44. [Frozen protocol](DIVRESOURCE_FIXED_ROSTER_HIERARCHY_FROZEN_20261201.md); [verified aggregate JSON](../results/divresource_fixed_roster_biomass_hierarchy_20261201_v0_1.json). All earlier model outcomes unchanged; no raw species/plot observations released.
