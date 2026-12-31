# Calm nights and lingering fireworks smoke in Maricopa County

How long does fireworks PM2.5 take to clear after July 4 and New Year's Eve (2015-2025),
and do calmer nights take longer?

## Main results
- Calmer nights took longer: Spearman rho -0.91 (New Year), -0.69 (July 4).
- Pooled across 22 nights (within-holiday shuffling), p < 0.0001 (added after main results).
- Median time back to normal: 8 h (New Year), 3 h (July 4), permutation p = 0.014.
  This gap is sensitive to analysis choices (p from 0.006 to 0.17).

## Running 
1. From https://aqs.epa.gov/aqsweb/airdata/download_files.html download the hourly zips
   for 88101 (PM2.5), 81102 (PM10) and WIND, 2015-2026, into one folder.
2. `pip install -r requirements.txt`
3. `python extract.py THAT_FOLDER`
4. `python analysis.py` writes `results/`
5. `python figures.py` writes `figures/`

## Files
- `analysis_plan.md`: rules fixed before results, plus later additions
- `results/night_results.csv`: one row per holiday night
- `results/site_night_results.csv`: one row per monitoring site per night
- `results/tests.csv`: tests under each rule version

Wildfire smoke was checked separately against NOAA HMS maps for July 4-5; no July night
was flagged. That check is not rerun by these scripts.


