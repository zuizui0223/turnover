# DivResource LEDA height + SLA realized FD (2026-12-02)

## Verdict and source boundary
The frozen primary reported-mean source arm is HOLD: only 3/8 species have eligible reported mean canopy height, while SLA has 8/8; valid-1 mean sensitivity also HOLD. The separately pre-fixed source-export single-value sensitivity has 8/8 for both axes and completed all original 64 plots, 28 matched contrasts. It is NOT promoted to the primary arm. LEDA single values may be derived from reported medians, means or bounds (heterogeneous reference protocols); these are fixed species-level reference proxies, not certified direct observations or plot-year phenotypes. Original source file SHA-256 matches, exact binomial matching and equal reference-weight medians used. CoRRE EDI public metadata HTTP403; seed mass 7/8 exact names, so three-axis HOLD, no imputation; BioCON 16-species complete trait coverage not available from LEDA. Kleyer et al. 2008 DOI 10.1111/j.1365-2745.2008.01430.x. No raw trait or biomass observations exported.

## Completed sensitivity, four-species fixed rosters
All values are fertilized minus control, equal-pool average, normalized log trait distances. Same field and rosters as #88, not independent field replication.

| Axis | Light | ΔQ | ΔG | Δconditional distance | encounter contribution | distance contribution | Δwithin-guild Q | Δbetween-guild Q |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Height | unshaded | +0.003257 | +0.229243 | -0.138539 | +0.068485 | -0.065228 | -0.014525 | +0.017783 |
| Height | shaded | -0.072817 | -0.347059 | +0.104860 | -0.119177 | +0.046360 | +0.036906 | -0.109722 |
| SLA | unshaded | +0.161559 | +0.229243 | +0.107291 | +0.110151 | +0.051408 | +0.005456 | +0.156104 |
| SLA | shaded | -0.222049 | -0.347059 | -0.232932 | -0.118758 | -0.103291 | -0.006066 | -0.215983 |
| Both | unshaded | +0.082408 | +0.229243 | -0.015624 | +0.089318 | -0.006910 | -0.004535 | +0.086943 |
| Both | shaded | -0.147433 | -0.347059 | -0.064036 | -0.118967 | -0.028466 | +0.015420 | -0.162853 |

B +346.2 unshaded, +195.2 shaded g/m². All three axes pass the fixed criterion (negative shaded contrast and more negative than unshaded in each pool); this criterion does not require positive unshaded contrast, and canopy height in pool A is slightly negative unshaded (-0.01358). Pooled interaction both -0.229841, A -0.308023, B -0.151660.

For the equal-weight two-axis Q decline under shade, 80.69% of the signed net decline is the encounter-frequency term and 19.31% the conditional distance term. SLA alone: 53.48% encounter, 46.52% distance. In height alone the conditional distance term is positive and partially offsets the negative encounter term. For SLA the conditional distance declines in both pools (A -0.45553, B -0.01033), very unequal magnitudes. For both-axis conditional distance A -0.12598, B -0.00209; no claim of uniform effect magnitude.

Exact algebra: within each matched roster arm, Qbar=Gbar D_eff; G=1-sum(p_i^2), D_eff=Qbar/Gbar. D_eff is encounter-weighted conditional distance among different species, itself depends on biomass weights; no actual changes in species trait coordinates. The two symmetric product contributions sum exactly to ΔQ. Equal-roster Q unchanged. This separates evenness from distance weighting without identifying a causal mechanism. Within-/between-guild partition is a different accounting, not additive to encounter/distance partition.

## Trait identity reference and two-species boundary
All 16 within-guild vector relabelings pass the fixed both-pool directional criterion for each axis. Observed pooled interaction ranks at or below count: height 13/16, SLA 11/16, both 13/16. Both-axis reference range -0.381667 to -0.205234, median -0.294963. Thus the directional result is not distinctive of original species-specific trait placement within functional groups under this descriptive reference. No permutation p-value or evidence for species-level trait sorting beyond guild structure. Two-species both-axis pooled ΔQ -0.058634 unshaded and -0.029781 shaded; reversal not reproduced. For pairs with both arms containing nonzero different-species encounter, conditional distance fixed by design. In shaded pairs some Gbar=0, so pooled conditional decomposition HOLD rather than deleting pairs.

## Scope and provenance
The finding is an exploratory, source-limited conditional result from one field with two original species pools, not population inference, independent replication, actual trait plasticity, causal FD→biomass, or evidence that trait-specific geometry is necessary. The important follow-up is full observed-source qualification across larger independent field programmes and comparison of encounter-normalized distances for multiple axes. Previous results and RC4 unchanged.

Actual CI #46825990416 SUCCESS (job 143271065306): https://github.com/zuizui0223/turnover/actions/runs/46825990416 ; aggregate artifact 15577462592, workflow-reported SHA256 fe5e600b2fb239347e0d4e24229ec6f535fcae57b820f617c133514abd170e8f. Permanent aggregate JSON taken from successful run log. All 18 parent summary replays max absolute error 0.
