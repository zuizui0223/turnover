# Nash's Field: matched N/P biomass-weighted reference FD — results (2026-12-09)

## Decision
Independent UK field programme relative to BioCON and NutNet. The fixed symmetric nutrient-axis specificity criterion FAILS: N-only addition contracts the N reference axis more than the P axis, but P-only addition does not preferentially contract the P axis. The asymmetry is retained in all four prespecified panels. This is descriptive within one field programme, not a replicated-site or population-level result. The mean C across both nutrients alone would obscure the failure on P.

## Source and harvest identity
Zenodo 18348312, original five files verified by published MD5 and SHA256; 38,778 mass records, 12 sampled years (1992–2013), 96 competition parent plots, 1,152 unique nutrient subplots, eight upper plots. Single-N/ single-P/control flags verified exactly; no K/Mg added in these arms. Source aboveground species mass includes authors' proportional redistribution of unsorted plant material; analysis sums known vascular taxon mass, no cover-to-biomass conversion, no uncertain mass-unit conversion. Original dose N 144 kg/ha/yr, P 35 kg/ha/yr and different fertiliser formulations; no claim of equal doses or equal limitation. Source reference Tian extended v1.0 raw table (DOI 10.5281/zenodo.11071944), 36,414 paired positive leaf N/P measurements; 79 exact binomials mapped to 80 of 131 vascular source taxon codes. No imputation, reference scaled over fixed taxonomy-level set, compiled study means/medians not certified pretreatment or local measured traits. Leaf concentration is not residual resource requirements. Source CI #48280877781 and artifact 16271222799 (reported ZIP SHA c4f21d1e4b955fde0c6e0bcf103af0c671ca6ee70a655985efb4f165d387ab0d).

First source-key check #48281384513 stopped before new numerical outcomes: unknown Bromus_sterilis 18 records; four duplicate taxon records in one harvest; three unidentified codes. Frozen source-only amendment excludes whole affected parent-year-arm harvests, not individual ambiguous species or averaged duplicate values; 22 distinct harvests quarantined from 1,582 recorded arms, leaving 1,560 valid. Explicit dead organic material Dom and bryophytes excluded from known vascular mass. Initial HOLD JSON preserved. Actual first-run artifact 16271851579 SHA ffb9cbc3bd08569a8189adc0936951dce21488fdeb2b85759492588088084a00.

## Prespecified panels
Primary independent other-upper-plot control donor roster: 340 same-parent/year treatment triples, eight upper plots, 49 upper-plot/year summaries. 353 incomplete triples; other eligibility failures 7 <3 taxa, 16 donor coverage <70%, 2 no donor, 1 zero scored mass. Median donor/C/N/P mass capture 99.98%/90.45%/91.61%/92.22%; actual minima 1.39%/0.47%/2.55% in target arms, so important coverage restriction. Roster size 3–16 (median 7). High actual-coverage (>=70% all arms) sensitivity 188 triples/45 upper-plot-years/eight upper plots; this conditions on treatment outcomes. Secondary fixed 79-taxon reference roster with target control coverage gate 343 triples; high coverage 326. Equal parents within upper-plot/year, equal years within upper plot, equal upper plots. No independent annual or plot pseudoreplication; no p-values or population CI. All FD contrasts are on normalized log concentration axes.

| Panel | Triple n | N add: ΔQ_N | N add: ΔQ_P | C_N | P add: ΔQ_N | P add: ΔQ_P | C_P | C_N neg upper /8 | C_P neg upper /8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| donor / all | 340 | -0.019157 | -0.006006 | -0.013152 | -0.001410 | 0.000828 | 0.002238 | 6 | 3 |
| donor / posttreatment_capture_sensitivity | 188 | -0.028025 | -0.011273 | -0.016752 | -0.005870 | -0.004041 | 0.001830 | 6 | 4 |
| taxonomy_control_conditioned / all | 343 | -0.021797 | -0.007958 | -0.013839 | 0.005338 | 0.006647 | 0.001308 | 5 | 4 |
| taxonomy_control_conditioned / posttreatment_capture_sensitivity | 326 | -0.022196 | -0.006816 | -0.015380 | 0.007108 | 0.007690 | 0.000582 | 5 | 4 |

## Known vascular biomass and conditional-distance accounting

| Panel | N-only geometric biomass change | P-only geometric biomass change | N positive upper /8 | P positive upper /8 |
|---|---:|---:|---:|---:|
| donor / all | +21.53% | +14.07% | 7 | 7 |
| donor / posttreatment_capture_sensitivity | +23.38% | +12.20% | 6 | 7 |
| taxonomy_control_conditioned / all | +25.71% | +15.28% | 7 | 7 |
| taxonomy_control_conditioned / posttreatment_capture_sensitivity | +23.23% | +13.61% | 7 | 6 |

Geometric change = exp(weighted mean log ratio)−1; not arithmetic mean dry mass change. Primary same-support 314 positive-G triples: N-add ΔQ_N = −0.014594 = encounter −0.010587 + conditional distance −0.004007; N-add ΔQ_P = −0.000859 = encounter −0.014043 + conditional distance +0.013184. Thus the N-versus-P difference in this restricted cohort is −0.013736; encounter difference +0.003456 partly offsets conditional distance difference −0.017192. Dominance alone does not account for the differential response, but these are algebraic reweighting components, not evidence of a specific selection mechanism. Conditional D changes N-add N axis −0.004924, P axis +0.032355; P-add N +0.005568, P +0.014918. The contrasting N/P direction persists in the high-coverage conditional panel. Do not present C_N and C_P as experimental causal FD effects. CWM was computed at the endpoint but not exported in this version; it is not used for any reported inference. No trait plasticity or actual individual trait values inferred.

## Interpretation and limits
Nitrogen-related contraction observed in BioCON now has a conceptual counterpart in an independent experiment with single-N versus single-P treatments, using different reference traits (leaf concentration rather than residual resource measurements). N axis response is stronger than P-axis response under N addition, and not reproduced symmetrically under P addition. The symmetric hypothesis that every added resource selectively contracts its matching trait axis is not supported. Doses, baseline limitation, species-pool geometry and other treatment context can differ. No causal FD→biomass, functional insurance, global generality or established mechanism. Next useful diagnostic: whether N/P asymmetry varies with independently measured pretreatment soil limitation or other randomized resource context (lime, herbivory); no new result on moderation in this PR. Original #95 Firn access HOLD and #97 predictive null, #98 coverage-sensitive NPK ordering unchanged. Main/RC4 untouched.

## Provenance
Corrected actual CI #48281663233 SUCCESS, job 148225575422; https://github.com/zuizui0223/turnover/actions/runs/48281663233. Aggregate artifact 16270934882, workflow-reported ZIP SHA256 8ae53087466a17c51ab63bb8f888b1d97c62eadae881f123ef4dc794576efe2b. Permanent JSON parsed from successful aggregate log; no raw records redistributed.
