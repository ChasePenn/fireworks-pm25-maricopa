# Analysis plan 
Written 2026-12-30, before any concentration data was opened.

**Question.** In Maricopa County, does fireworks PM2.5 take longer to return to baseline
after New Year's Eve than after July 4, and do calmer nights take longer to return to baseline?

**Unit.** One holiday night. Sites share the same weather. Thus, sites are combined
(median) into one value per night. About 22 nights in 2015-2026.

**Window.** 6 pm on the holiday to 6 pm the next day, hourly.
**Baseline.** Median for the same site and clock hour, June 10-23 (for July) or
Dec 10-22 (for New Year), same year. Excess = observed - baseline.
**Event rule.** Peak between 8 pm and 3 am with excess of at least 20 ug/m3.
Nights below this are reported, not analyzed.

**Primary outcome.** Hours from the peak until 2 hours in a row are at or below the
baseline 90th percentile (same site, same clock hours). If that does not happen
within the window, record "at least" that many hours. Higher peak can take longer to return even if the air clears equally fast.
**Secondary.** Half-life of the excess: straight-line fit to log(excess) from the peak
until it first drops below 10% of the peak (at least 4 hours).
**Sensitivity.** Baseline 75th percentile; 3 hours in a row; 35 ug/m3 threshold.

**Predictors.** (1) Mean wind speed, 6 hours after the peak. (2) Later: inversion
strength, only if a reliable temperature profile source is found and checked.

**Tests.** Permutation test of median hours, New Year vs July 4. Spearman
correlation of hours with wind, separately for each holiday. Report every
night on the figures. No multi-variable model.

**Flag rules (2026-12-30).**
Dust night: between 6 pm and 6 pm, any one site has 2 hours in a row with PM10 >= 150 ug/m3 and PM2.5/PM10 <= 0.2
(ratio follows the Phoenix screening in Atmos. Chem. Phys. 15:12595, 2015; the 150 cutoff is our choice).
Wildfire smoke night (July only): a NOAA HMS Medium or Heavy smoke polygon covers any study site on July 4 or 5.
Light smoke is not counted (Int. J. Wildland Fire, WF23148). Winter nights are not checked for smoke.
Flagged nights stay in; results are shown with and without them.

**Exclusions, fixed now.** Site-night with more than 2 missing hours from peak to
peak+12. Dust and smoke nights are flagged by the rules above.

**Limits.** Holiday and season cannot be separated. Winter wood smoke adds to New
Year excess. Morning traffic and new fireworks can interrupt decay. This shows
association, not cause.

**Figures.** (1) Excess by hour, both holidays. (2) Hours to baseline per night, with peak height.
(3) Hours to baseline against wind speed.

## Changes after the main results 
Added after results were seen, and labelled as such:
- Partial rank correlation of hours with wind, holding peak height fixed.
- Pooled 22-night test, shuffling only within each holiday.
- Leave-one-night-out range of each correlation.
Wording note: "peak between 8 pm and 3 am" means hours starting 20:00 through 02:00.
Inversion strength (predictor 2) was not added.
