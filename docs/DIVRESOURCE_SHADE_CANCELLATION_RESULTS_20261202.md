# DivResource shade cancellation results (2026-12-02)

## Decision
Fixed primary four-species directional criterion passes descriptively: shade increases the local grass/forb cancellation fraction (S-T)/S in both disjoint source pools and pooled. Secondary cross-group two-species criterion fails in pool A. Absolute local cancellation does not increase uniformly. This is a conditional result in one field programme (already included in PR #80), not a new independent experiment, a universal shade effect, or a pure richness moderation effect.

Original source: Siebenkäs, Schumacher & Roscher (2016), DOI 10.1371/journal.pone.0158110; original S5 and S6 SHA-256 pinned in adapter. All 96 species-sum checks, 64 author NE and 64 Fox identities pass; all 18 parent summary comparisons replay exactly (maximum absolute error 0). Same 16 four-species and 48 two-species physical plots, two disjoint pools, eight physical shade blocks; no physical plot-pairing inference. Three synthetic cancellation fixtures pass. Original 2013 nutrient manipulation is not identical to BioCON's N-only enrichment.

## Pooled contrasts (g/m², natural-log entropy)
| Fixed roster class | Shade | n contrasts | S | T | V | U | S-T | (S-T)/S | (S-T)/(S-U) | mean signed B | mean signed H_species |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Four species | 0 | 2 | 455.05 | 346.20 | 346.20 | 346.20 | 108.85 | 23.92% | 100% | +346.20 | +0.30805 |
| Four species | 1 | 2 | 443.90 | 195.20 | 195.20 | 195.20 | 248.70 | 56.03% | 100% | +195.20 | -0.61118 |
| Two species cross-group | 0 | 8 | 641.175 | 515.45 | 510.15 | 510.15 | 125.725 | 19.61% | 95.95% | +510.15 | -0.13079 |
| Two species cross-group | 1 | 8 | 255.85 | 157.10 | 6.925 | 5.625 | 98.75 | 38.60% | 39.46% | +5.625 | -0.14267 |
| Two species single-group | 0 | 4 | 520.625 | 520.625 | 520.625 | 520.625 | 0 | 0% | undefined | +520.625 | -0.12377 |
| Two species single-group | 1 | 4 | 179.075 | 179.075 | 58.975 | 50.725 | 0 | 0% | 0% | -50.725 | -0.04421 |
| All two species | 0 | 12 | 600.9917 | 517.175 | 513.6417 | 513.6417 | 83.8167 | 13.95% | 95.95% | +513.6417 | -0.12845 |
| All two species | 1 | 12 | 230.2583 | 164.425 | 15.0417 | 13.1583 | 65.8333 | 28.59% | 30.32% | -13.1583 | -0.10985 |

S mean absolute sum of group contrasts, T mean absolute total contrast, V mean absolute pool-average total, U absolute pooled total mean. No time dimension. These are treatment-arm mean contrasts within fixed roster x shade, not individual paired plants. Values of approximately zero may differ by floating-point roundoff.

Primary shade increment in local/S is +32.106 percentage points pooled; A +10.896 pp (53.674 to 64.570%), B +52.160 pp (0 to 52.160%). Absolute local amplitude increases pooled +139.85 but falls in A by 39.10 g/m² and rises in B by 318.8. All four total contrasts positive; species entropy direction reverses in both pools. Local/(S-U)=100% by design when each shade has one contrast per pool and all total changes share a sign, not independent evidence for biological compensation.

Cross-group pairs: local/S rises pooled +18.988 pp; A falls 35.360 to 30.226%, B rises 2.670 to 42.703%. Absolute local amplitude falls pooled by 26.975 g/m². Under shade 5/8 contrasts grass up, forb down (vs 3/8 unshaded). The shaded net total mean is +5.625, but mean absolute total response is 157.10. Of S-U=250.225, local group cancellation 98.75 (39.46%), within-pool cross-roster pooling 150.175 (60.02%), between-pool pooling 1.30 (0.52%). Thus the earlier 97.55% grand-mean group cancellation is not representative of local offsets. Under shade, single-group pairs can show grand-mean group cancellation 60.29% despite structural zero local cancellation; this is a known design distinction, not empirical cross-guild compensation.

## Scientific scope
Across BioCON and DivResource, group allocation contrasts may be obscured by total biomass and averaging; the relative contribution of local offset vs pooling depends on cohort/resource context. Four-species contrast passes the fixed descriptive direction but two-species does not generalize, and the local mass amplitude response varies. With two source pools in one field, no population CI or p-value, no assertion of equivalence, competitive interaction dynamics, continuous FD causal effect, or cross-experiment pooled estimate. The source grouping, treatment and local stratum differ from BioCON. Prior results and RC4 unchanged. All raw species rows remain unexported.

Actual source CI #46819329367 SUCCESS (job 143248825785): https://github.com/zuizui0223/turnover/actions/runs/46819329367 ; artifact 15574636356, workflow-reported SHA256 20a3434ee6427900e087c52c807220de9c7a4b57c566bdac3f12d17b0e515c68. Permanent JSON obtained from successful aggregate log. 
