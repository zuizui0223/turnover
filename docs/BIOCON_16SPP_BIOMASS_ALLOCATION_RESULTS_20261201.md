# BioCON E141: hierarchical realized biomass diversity under long-term N enrichment

## Results and decision
In fixed-composition 16-species mixtures, the 24-year ring-equal N contrast is +1.5356 g dry aboveground mass/m² (descriptive ring bootstrap −35.0774 to +31.7827), not evidence of an increase or an equivalence test. Species biomass Shannon entropy declines by −0.064919 nats in all six ring longitudinal means, decomposed exactly into among-functional-group entropy −0.098187 and biomass-weighted conditional within-group entropy +0.033268. The latter is not an unweighted within-guild diversity increase. A supported-subset diagnostic separates reweighting from conditional changes (below). Prior C3/legume treatment response literature is not new; the contribution here is the same-cohort hierarchical allocation accounting with constant initially sown richness and species identity. One field programme, six whole rings, repeated years, exploratory after other BioCON analyses.

## Source and support
Huang et al. (2025) *Nature Communications*, DOI 10.1038/s41467-025-62691-0; original Figshare v3 DOI 10.6084/m9.figshare.26841637.v3, source CSV file 54836267 MD5 8185b8effca37c8740ad065c53eb75d2. Official E141 design and published species identities: https://cedarcreek.umn.edu/research/experiments/e141 . Mohanbabu et al. (2024) *Global Change Biology*, DOI 10.1111/gcb.17476 already studied long-term functional-group responses. No independent new field experiment. Original species-specific mass and functional-group labels, not quantitative pre-treatment SLA or root traits.

48 original physical main 16-sown-species plots, 12 per CO2×N assignment, 1152 expected August plot-years in 1998–2021, 1150 valid; one missing total or species mass and one species-sum/total mismatch excluded by pre-fixed source rule. All 24 common years, all six rings, all 48 plots represented. 144 paired ring-year N arm contrasts; 46 complete plots retained in the sensitivity (1104 plot-years). All species had equal initial seed mass, not equal initial individuals. The four source groups (C3, C4, legume, forb) each have four planted species. No extra water or warming accepted. Original SLA measurement-year HOLD unchanged.

## Fixed 24-year response contrasts
N-enriched minus ambient N, mean within each ring/year arm, years equally weighted within ring and rings equally weighted (three rings per CO2 level). Entropy in natural-log nats; masses g/m²; shares proportions, not percentage points. 10,000 ring-resampling draws stratified by CO2; only six longitudinal ring summaries, no within-ring plot or temporal resampling, descriptive intervals only.

| Response | Mean difference | 95% descriptive ring resampling range | Positive rings | Negative rings |
|---|---:|---:|---:|---:|
| B | +1.53563 | -35.07744, +31.78270 | 4/6 | 2/6 |
| H_species | -0.06492 | -0.09321, -0.03663 | 0/6 | 6/6 |
| H_guild | -0.09819 | -0.12495, -0.07143 | 0/6 | 6/6 |
| H_within | +0.03327 | +0.02849, +0.03882 | 6/6 | 0/6 |
| effective_species | -0.22700 | -0.33530, -0.13584 | 1/6 | 5/6 |
| effective_guilds | -0.22549 | -0.28719, -0.16380 | 0/6 | 6/6 |
| realized_richness | -0.80324 | -1.01736, -0.58912 | 0/6 | 6/6 |
| top_species_share | +0.00802 | -0.00077, +0.01680 | 4/6 | 2/6 |
| mass_C3 | +54.42177 | +49.73636, +58.96120 | 6/6 | 0/6 |
| mass_C4 | +2.30227 | -30.30443, +34.90896 | 3/6 | 3/6 |
| mass_legume | -67.47866 | -76.14269, -59.63444 | 0/6 | 6/6 |
| mass_forb | +12.29026 | -0.89576, +23.96017 | 3/6 | 3/6 |
| share_C3 | +0.14405 | +0.11709, +0.17731 | 6/6 | 0/6 |
| share_C4 | -0.01149 | -0.03899, +0.01505 | 3/6 | 3/6 |
| share_legume | -0.14422 | -0.16357, -0.12730 | 0/6 | 6/6 |
| share_forb | +0.01165 | -0.00430, +0.02862 | 4/6 | 2/6 |

## Exact mass and entropy accounting
Long-term average group-mass changes sum exactly to total: +54.4218 (C3) +2.3023 (C4) −67.4787 (legumes) +12.2903 (forbs) = +1.5356 g/m² (arithmetic on signed grand-mean contrasts). 98.8749% of the sum of absolute group-level **grand-mean** shifts cancels in their signed sum, not a mean ring-year cancellation rate or proof of active compensatory dynamics. C3 biomass share rises 14.405 percentage points, legume share falls 14.422 pp. Both absolute and relative contrasts have the same direction in all six rings. The total biomass interval is broad: do not claim that total biomass is unchanged by an equivalence criterion.

H_species = H_guild + sum(q_g H_conditional_g). Whole-cohort ΔH_species = −0.064919 = −0.098187 +0.033268 nats. For the 84/144 ring-years with positive mean biomass share of every guild in both N arms, the optional symmetric within-component decomposition yields ΔH_within +0.043982 = +0.097775 (share reweighting) −0.053793 (conditional entropy change). These are equal-ring means using each ring's supported years, not all 24 years or the full cohort. This explains why weighted within-guild entropy can rise while conditional entropy changes oppose that rise. No causal pathway or direct within-group competition mechanism identified. The decomposition changes two coupled terms algebraically. Guild entropy decline is not the same as a decline in original sown guild richness, nor a measure of continuous-trait FD.

## Sensitivity and time
46 complete physical plots, all 24 years: B +1.1812, H_species −0.071028, H_guild −0.098833, H_within +0.027805. Fixed first/second 12-year halves: H_species −0.025711/−0.104126; H_guild −0.069896/−0.126478, H_within +0.044185/+0.022351. These suggest stronger long-term entropy decline in the latter half, but no separately estimated temporal contrast CI and no monotonic time-trend claim. N effect on H_guild: ambient CO2 −0.130839, enriched CO2 −0.065535; difference +0.065304. Only 3 rings per CO2 condition. Combined effect and all component results (including C4/forbs and uncertainty) are retained; no new metric selection.

## Boundaries and provenance
This is a fixed-roster realized-abundance result, not assigned FD causal intervention, species extirpation (a zero in clipstrip is non-detection of biomass, not proof of absence in entire plot), direct mechanistic compensation, or K/rho-to-FD-to-biomass mediation. The initial roster is constant but realized abundance and detection vary. Only one field and six rings; annual harvests not independent studies. All earlier results and RC4 remain unchanged. Original source sum/accounting checks and known-truth fixture succeeded.
- [Fixed protocol](BIOCON_16SPP_BIOMASS_ALLOCATION_FROZEN_20261201.md)
- [Original-data CI #46453048826](https://github.com/zuizui0223/turnover/actions/runs/46453048826) SUCCESS, artifact 15394503707, sha256:7a56d8be9e9026ad95566ba36b06073a9d026bec6fe2b1c62db3222cb1b8289a
- [Aggregate JSON](../results/biocon_16spp_biomass_allocation_20261201_v0_1.json)
