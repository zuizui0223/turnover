# NPK-D 26-site resource interaction and conditional transfer: verified results

## Decision and limits
The site-average log factorial interaction in recorded aboveground biomass was close to zero: −1.18% relative to multiplicative independence (95% site-resampling interval −8.01% to +6.95%). Both learned interaction models worsened heldout prediction relative to multiplicative independence. This is an additional analysis of Bondaruk et al. 2025 (DOI 10.1038/s41559-025-02705-8), not a discovery of the published nutrient/drought main effects. The group-allocation/FD question is not answered. Drought is not shade, total biomass is not NDE, and this study did not manipulate FD.

## Source and estimand
Original Figshare v1 DOI 10.6084/m9.figshare.27249012.v1, total CSV 49849152 MD5 f1a6d849505abaee45d7cbba567655c4; group XLSX 51469223 MD5 c5507bb26e05d1c244525ca9ad746cf8. All three author files passed MD5/size in inventory run #46272777973. 491 original source records, 26 sites, seven distinct first-treatment calendar years, no missing mass records, all 26 sites eligible. Control 123, nutrient 125, drought 123, combined 120 records. 467 distinct site×year×plot labels, 24 labels reused across treatments; 491 distinct site×year×plot×fert×drought record keys. No certified physical block key. This is a **site-marginal reported-arm** comparison; one site contributes one vote, not 491 independent physical plots. Within each site and treatment, use the arithmetic mean of observed source mass. All four cells have 3–10 records and positive cell means. Earlier strict plot/block identity and unconditional group allocation gates remain HOLD.

The first inventory encountered an unavailable metadata download URL key; use the official file-ID endpoints. Initial effect runs stopped on the original CSV dialect, cross-treatment reuse of plot labels, and an unrecognized group mass token. The delimiter was fixed, and a separate site-marginal source-record estimand was documented **before estimating numerical effects**. The group diagnostic was separated from the total-biomass analysis. The group XLSX has no shared plot/block keys, unequal record counts, and a literal 'nd' in graminoids.biom_n. Its meaning was not assumed to be zero or missing. No group share or component model was fitted.

## Actual analysis
For site treatment means B00, B10, B01, B11 (control, fertilizer, drought, joint), log I = log(B11)−log(B10)−log(B01)+log(B00). The site-average geometric relative interaction is 100×(exp(mean(I))−1). Raw additive interaction is a distinct scale. Site bootstrap: 10,000 draws, seed 20261129, descriptive percentile interval, no within-site block or sampling-error propagation.

| Conditional comparison | Geometric change | Site-resampling 95% interval |
|---|---:|---:|
| Nutrient without drought | +26.45% | +11.03% to +45.07% |
| Nutrient with drought | +24.95% | +10.01% to +41.79% |
| Drought without nutrient | −12.75% | −24.01% to −2.70% |
| Drought with nutrient | −13.78% | −23.46% to −3.88% |
| Joint vs control | +9.03% | −8.22% to +29.34% |
| Multiplicative interaction | −1.18% | −8.01% to +6.95% |

Positive interaction at 10 sites, negative at 15, zero (within 1e-12) at one. Additive interaction −6.7697 in original source mass units (site interval −28.6983,+16.2519); additive and log interaction signs agree at 23/26 sites. These are distinct estimands from the original paper's model.

## Conditional joint-treatment prediction
The withheld site's control, nutrient-only and drought-only means are known. Predict log B11 with the multiplicative-independence formula; alternatives learn a constant interaction or a linear aridity interaction from 25 other sites. All 26 sites had source AI and all three models used exactly the same withheld outcomes. No predictor search or observed post-treatment group predictors.

| Model | SSE(log B11) | Gain vs multiplicative null | Fixed-OOF site-resampling 95% gain interval |
|---|---:|---:|---:|
| Multiplicative independence | 0.990916 | reference | — |
| Training-site mean interaction | 1.067781 | −7.757% | −11.997% to −0.404% |
| Training-site AI regression | 1.046522 | −5.612% | −14.471% to +7.552% |

Adding AI to the learned-intercept model gives +1.991% (−8.695% to +12.618%), but both alternatives are worse at the point estimate than the multiplicative null. AI prediction beats the null in 7/26 sites; the uncertainty spans zero. These intervals resample fixed heldout errors, not refitted models, and sites within regions may be spatially dependent. The result does not show exact independence, prove zero ecological interaction, negate the original paper, or forecast an entirely unobserved site's joint biomass without single-arm measurements.

## Status
The original factorial functional group allocation test is unidentifiable from the available plot/block metadata, and the additional group source parser returned HOLD at the unverified 'nd' token. Do not impute group absences or infer compensating group responses from near-zero total interaction. The new macro comparison is a distinct **total biomass** boundary on the resource-context hypothesis. No previous DivResource, Jena, trait-memory or manuscript results changed.

[Original-data run #46273360653](https://github.com/zuizui0223/turnover/actions/runs/46273360653) SUCCESS; aggregate artifact #15314947885 SHA256 699a4dfcff6270ee0ff05d27deb4aad5028d9d855b185fccf512e6c5a04a7acd; [numeric results](../results/npkd_site_marginal_interaction_transfer_20261129_v0_1.json). No raw source observations redistributed.
