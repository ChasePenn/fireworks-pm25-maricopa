"""Fireworks PM2.5 duration, July 4 vs New Year's Eve, Maricopa County.
Run extract.py first. Writes results/*.csv. Rules are in analysis_plan.md."""
from itertools import combinations
import os
import numpy as np
import pandas as pd
from scipy import stats

HOLIDAYS = {"July 4": ((7, 4), (6, 10), (6, 23)), "New Year": ((12, 31), (12, 10), (12, 22))}
YEARS = range(2015, 2026)

def load(name):
    d = pd.read_csv(f"data/{name}.csv.gz", dtype={"Time Local": str})
    t = pd.to_datetime(d["Date Local"] + " " + d["Time Local"])
    # several instruments at one site are averaged
    return d.assign(t=t).groupby(["Site Num", "t"])["Sample Measurement"].mean()

pm25, pm10 = load("pm25"), load("pm10")
w = pd.read_csv("data/wind.csv.gz", dtype={"Time Local": str})
w["t"] = pd.to_datetime(w["Date Local"] + " " + w["Time Local"])
wind = w.groupby(["Site Num", "t"])["Sample Measurement"].mean().groupby("t").median()
sites = {s: g.droplevel(0) for s, g in pm25.groupby(level=0)}

def site_night(s, year, kind, pct=90, run=2, min_peak=20):
    (m, d), (bm, b0), (_, b1) = HOLIDAYS[kind]
    x = sites[s]
    start = pd.Timestamp(year, m, d, 18)
    obs = x.reindex(pd.date_range(start, periods=24, freq="h"))
    base = x[pd.Timestamp(year, bm, b0): pd.Timestamp(year, bm, b1, 23)]
    g = base.groupby(base.index.hour)
    ok = g.count() >= 7
    med, lim = g.median()[ok], g.quantile(pct / 100)[ok]
    med, lim = med.reindex(obs.index.hour).to_numpy(), lim.reindex(obs.index.hour).to_numpy()
    exc = obs.to_numpy() - med
    night = exc[2:9]                      # hours starting 20:00 to 02:00
    if np.isnan(night).all() or np.nanmax(night) < min_peak:
        return None
    p = 2 + int(np.nanargmax(night))
    if np.isnan((obs.to_numpy() - med)[p:p + 13]).sum() > 2:
        return None
    below = obs.to_numpy() <= lim
    hours, censored = len(obs) - 1 - p, True
    for i in range(p + 1, len(obs) - run + 1):
        if below[i:i + run].all():
            hours, censored = i - p, False
            break
    seg = []
    for v in exc[p:]:
        if np.isnan(v):
            continue
        if v < 0.1 * exc[p]:
            break
        seg.append(v)
    half = np.nan
    if len(seg) >= 4:
        slope = np.polyfit(np.arange(len(seg)), np.log(seg), 1)[0]
        half = np.log(2) / -slope if slope < 0 else np.nan
    return dict(site=s, hours=hours, censored=censored, peak=exc[p], half_life=half,
                peak_time=obs.index[p])

def dust(year, kind):
    (m, d) = HOLIDAYS[kind][0]
    idx = pd.date_range(pd.Timestamp(year, m, d, 18), periods=24, freq="h")
    for s in pm10.index.levels[0]:
        if s not in sites or s not in pm10.index.get_level_values(0):
            continue
        a = pm10.loc[s].reindex(idx)
        r = sites[s].reindex(idx) / a
        f = ((a >= 150) & (r <= 0.2)).to_numpy()
        if (f[:-1] & f[1:]).any():
            return True
    return False

def nights(**rules):
    out, site_rows = [], []
    for kind in HOLIDAYS:
        for year in YEARS:
            rows = [r for s in sites if (r := site_night(s, year, kind, **rules))]
            if not rows:
                continue
            df = pd.DataFrame(rows)
            peak_t = df.peak_time.quantile(0.5).floor("h")   # median site peak hour
            after = wind.reindex(pd.date_range(peak_t + pd.Timedelta("1h"), periods=6, freq="h"))
            out.append(dict(holiday=kind, year=year, sites=len(df), hours=df.hours.median(),
                            censored_sites=int(df.censored.sum()), peak=df.peak.median(),
                            half_life=df.half_life.median(), wind=after.mean()))
            site_rows += [dict(holiday=kind, year=year, **r) for r in rows]
    return pd.DataFrame(out), pd.DataFrame(site_rows)

def perm_p(a, b):
    """Exact two-sided permutation test on the difference of medians."""
    v = np.r_[a, b]
    obs = abs(np.median(a) - np.median(b))
    idx = np.array(list(combinations(range(len(v)), len(a))))
    mask = np.zeros((len(idx), len(v)), bool)
    np.put_along_axis(mask, idx, True, axis=1)
    diff = np.median(v[idx], axis=1) - np.median(v[np.nonzero(~mask)[1].reshape(len(idx), -1)], axis=1)
    return float(np.mean(np.abs(diff) >= obs - 1e-9))

def partial_rho(d):
    r = d[["hours", "wind", "peak"]].rank().corr()
    hw, hp, wp = r.loc["hours", "wind"], r.loc["hours", "peak"], r.loc["wind", "peak"]
    return (hw - hp * wp) / np.sqrt((1 - hp**2) * (1 - wp**2))

def pooled_p(t, n=200_000, seed=1):
    """Added after the main results: wind vs hours across all 22 nights,
    shuffling only within each holiday."""
    rng = np.random.default_rng(seed)
    pairs = []
    for _, g in t.groupby("holiday"):
        x, y = stats.rankdata(g.wind), stats.rankdata(g.hours)
        pairs.append((x - x.mean(), y - y.mean()))
    obs = sum(x @ y for x, y in pairs)
    sim = sum(rng.permuted(np.tile(y, (n, 1)), axis=1) @ x for x, y in pairs)
    return (np.sum(sim <= obs + 1e-9) * 2 + 1) / (n + 1)

def leave_one_out(g):
    r = [stats.spearmanr(g.wind.drop(i), g.hours.drop(i)).statistic for i in g.index]
    return min(r), max(r)

def test_row(label, t):
    ny, jl = t[t.holiday == "New Year"], t[t.holiday == "July 4"]
    out = dict(version=label, n_ny=len(ny), n_july=len(jl), ny_hours=ny.hours.median(),
               july_hours=jl.hours.median(), perm_p=perm_p(ny.hours.to_numpy(), jl.hours.to_numpy()))
    for name, g in [("ny", ny), ("july", jl)]:
        res = stats.spearmanr(g.wind, g.hours)
        out[f"{name}_rho"], out[f"{name}_rho_p"] = res.statistic, res.pvalue
    return out

if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    main, by_site = nights()
    main["dust"] = [dust(y, k) for y, k in zip(main.year, main.holiday)]
    main.to_csv("results/night_results.csv", index=False)
    by_site.to_csv("results/site_night_results.csv", index=False)
    tests = [test_row("main", main), test_row("no dust nights", main[~main.dust]),
             test_row("75th percentile limit", nights(pct=75)[0]),
             test_row("3 hours in a row", nights(run=3)[0]),
             test_row("35 ug/m3 peak", nights(min_peak=35)[0])]
    pd.DataFrame(tests).to_csv("results/tests.csv", index=False)
    pd.set_option("display.width", 200)
    print(main.round(2).to_string(index=False))
    print(pd.DataFrame(tests).round(3).to_string(index=False))
    for k, g in main.groupby("holiday"):
        print(k, "medians", g[["hours","peak","half_life","wind"]].median().round(2).to_dict(),
              "partial rho", round(partial_rho(g), 2),
              "leave-one-night-out rho", [round(float(v), 2) for v in leave_one_out(g)])
    print("pooled 22-night p", pooled_p(main))
