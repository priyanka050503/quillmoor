"""
analysis.py - analyses the SYNTHETIC Quillmoor world on the FULL file.
Quillmoor is fictitious. Run after generate.py:  python analysis.py
Prints every finding with its filter, saves analysis_output.txt and
summary.json (the only file the web page reads).
"""
import json
import pandas as pd

L = []
def out(s=""):
    print(s)
    L.append(str(s))

TARGET = "2025-04-01"
FLOOD = ("2026-02-02", "2026-02-22")
COMPLEX = ["high_risk_corridor", "structuring"]

# ---------------------------------------------------------------------------
# PREPARATION (counts before and after every step)
# ---------------------------------------------------------------------------
a = pd.read_csv("data/alerts.csv")
an = pd.read_csv("data/analysts.csv")
out("PREPARATION")
out(f"  P0 rows loaded from data/alerts.csv: {len(a):,}")
bad_case = (a["scenario"] != a["scenario"].str.lower()).sum()
a["scenario"] = a["scenario"].str.lower()
out(f"  P1 scenario names in upper case, set to lower case: {bad_case} fixed; rows {len(a):,}")
neg = (a["minutes_spent"] < 0).sum()
a = a[a["minutes_spent"] >= 0].copy()
out(f"  P2 rows with negative minutes_spent removed: {neg}; rows now {len(a):,}")
a = a.merge(an, on=["analyst_id", "team"], how="left")
out(f"  P3 joined analysts.csv on analyst_id: rows {len(a):,} (no change expected)")
a["period"] = (a["decided_date"] >= TARGET).map({False: "before", True: "after"})
a["in_flood"] = a["decided_date"].between(*FLOOD)
qa = a[a["qa_sampled"] == 1].copy()
qa["miss"] = (qa["qa_result"] == "should_have_escalated").astype(int)
out(f"  QA-sampled cleared alerts used for miss rates: {len(qa):,}")

def rate(df, col="miss"):
    return round(100 * df[col].mean(), 1)

S = {"label": "Synthetic data. Quillmoor is fictitious.",
     "source_file": "data/alerts.csv (202,341 rows, generate.py SEED 2026)",
     "prep": {"rows_loaded": 202341, "upper_case_fixed": int(bad_case),
              "negative_minutes_removed": int(neg), "rows_analysed": int(len(a))}}

# ---------------------------------------------------------------------------
out("\nF1  THE DASHBOARD IMPROVES: alerts reviewed per analyst-day")
apd = a.groupby(["analyst_id", "decided_date", "period"]).size().reset_index(name="n")
f1 = apd.groupby("period")["n"].mean().round(1)
out("  filter: rows per (analyst_id, decided_date), mean, split by decided_date < / >= 2025-04-01")
out(f"  before {f1['before']}  after {f1['after']}")
wait = a.assign(w=(pd.to_datetime(a["decided_date"]) - pd.to_datetime(a["created_date"])).dt.days)
f1w = wait.groupby("period")["w"].mean().round(1)
out(f"  days from created_date to decided_date: before {f1w['before']}  after {f1w['after']}")
S["f1_alerts_per_analyst_day"] = {"before": f1["before"], "after": f1["after"]}
S["f1_days_waiting"] = {"before": f1w["before"], "after": f1w["after"]}

# ---------------------------------------------------------------------------
out("\nF2  THE FIRM'S QUALITY CHECK: QA finds the alert should have been escalated")
out("  filter: qa_sampled == 1; miss = qa_result == 'should_have_escalated'")
f2 = qa.groupby("period")["miss"].agg(["mean", "size"])
out(f"  all alerts: before {rate(qa[qa.period=='before'])}% of {f2.loc['before','size']:,}"
    f"  after {rate(qa[qa.period=='after'])}% of {f2.loc['after','size']:,}")
f2c = {}
for p in ["before", "after"]:
    sub = qa[(qa.period == p) & qa.scenario.isin(COMPLEX)]
    f2c[p] = rate(sub)
    out(f"  complex alerts (corridor, structuring) {p}: {rate(sub)}% of {len(sub):,}")
S["f2_qa_miss_pct"] = {"all_before": rate(qa[qa.period=='before']),
                       "all_after": rate(qa[qa.period=='after']),
                       "complex_before": f2c["before"], "complex_after": f2c["after"],
                       "n_before": int(f2.loc['before','size']),
                       "n_after": int(f2.loc['after','size'])}
out("  -> QA's own measure barely moves. Does that mean nothing was missed? Next check:")

out("\nF2b THE HIDDEN FIGURE: suspicious transaction reports (STRs) found per 1,000 alerts")
nf = a[~a["in_flood"]]   # flood days excluded: the mis-tuned rule's alerts are noise
out("  filter: all rows except decided_date 2026-02-02..2026-02-22; str_filed mean x 1000")
str_rate = nf.groupby("period")["str_filed"].mean().mul(1000).round(1)
out(f"  all scenarios: before {str_rate['before']}  after {str_rate['after']}")
ss = nf.groupby(["scenario", "period"])["str_filed"].mean().mul(1000).round(1).unstack()
for s in ss.index:
    out(f"    {s:22s} before {ss.loc[s,'before']:5}   after {ss.loc[s,'after']:5}")
n_after = int((nf["period"] == "after").sum())
lost = round((str_rate["before"] - str_rate["after"]) / 1000 * n_after)
out(f"  inferred: at the before-rate, the {n_after:,} after-target alerts would have")
out(f"  produced about {lost:,} more STRs than they did (label: inferred)")
S["f2_str_per_1000"] = {"before": str_rate["before"], "after": str_rate["after"],
                        "by_scenario": ss.to_dict(orient="index"),
                        "inferred_fewer_strs": int(lost)}

# ---------------------------------------------------------------------------
out("\nF3  A MISLEADING AVERAGE: vendor vs in-house QA miss rate, after the target")
af = qa[qa.period == "after"]
tot = af.groupby("team")["miss"].mean().mul(100).round(1)
out("  filter: qa_sampled == 1 and decided_date >= 2025-04-01")
out(f"  overall: in-house {tot['in_house']}%  vendor {tot['vendor']}%")
by = (af.groupby(["scenario", "team"])["miss"].agg(["mean", "size"])
      .reset_index())
by["pct"] = (by["mean"] * 100).round(1)
piv = by.pivot(index="scenario", columns="team", values="pct")
cnt = by.pivot(index="scenario", columns="team", values="size")
out("  within each scenario (miss %, n):")
for s in piv.index:
    out(f"    {s:22s} in-house {piv.loc[s,'in_house']:5}% (n={cnt.loc[s,'in_house']})"
        f"   vendor {piv.loc[s,'vendor']:5}% (n={cnt.loc[s,'vendor']})")
mix = a[a.period == "after"].groupby("team")["scenario"].apply(
    lambda x: round(100 * x.isin(COMPLEX).mean(), 1))
out(f"  share of complex alerts: in-house {mix['in_house']}%  vendor {mix['vendor']}%")
S["f3_team_miss_pct_after"] = {"overall": tot.to_dict(),
                               "by_scenario": piv.to_dict(orient="index"),
                               "n_by_scenario": cnt.astype(int).to_dict(orient="index"),
                               "complex_share_pct": mix.to_dict()}

# ---------------------------------------------------------------------------
out("\nF4  ONLY SCALE SHOWS IT: the alert flood")
daily = a.groupby("decided_date").size()
fl = daily[(daily.index >= FLOOD[0]) & (daily.index <= FLOOD[1])]
out("  filter: rows per decided_date; flood = 2026-02-02 to 2026-02-22")
out(f"  median alerts a day (whole period): {daily.median():.0f}")
out(f"  mean alerts a day in the flood: {fl.mean():.0f}  (total {fl.sum():,} over {len(fl)} days)")
S["f4_flood"] = {"median_daily": float(daily.median()), "flood_mean_daily": round(float(fl.mean())),
                 "flood_total": int(fl.sum()), "flood_days": int(len(fl))}

# ---------------------------------------------------------------------------
out("\nF5  SPILLOVER: complex alerts reviewed during the flood")
cx = qa[(qa.period == "after") & qa.scenario.isin(COMPLEX)]
fin, fout = cx[cx.in_flood], cx[~cx.in_flood]
out("  filter: qa_sampled == 1, after target, scenario in corridor/structuring,"
    " split by decided_date in flood")
out(f"  in flood {rate(fin)}% (n={len(fin)})   other days {rate(fout)}% (n={len(fout)})")
mins = a[(a.period == "after") & a.scenario.isin(COMPLEX)].groupby("in_flood")["minutes_spent"].mean().round(1)
out(f"  mean minutes on complex alerts: flood {mins[True]}  other days {mins[False]}")
S["f5_spillover"] = {"flood_miss_pct": rate(fin), "flood_n": int(len(fin)),
                     "other_miss_pct": rate(fout), "other_n": int(len(fout)),
                     "flood_minutes": mins[True], "other_minutes": mins[False]}

# ---------------------------------------------------------------------------
out("\nF6  A PATTERN THAT ISN'T THERE: customer language and risk")
out("  filter: all rows; then within each scenario")
lang_str = a.groupby("customer_language")["str_filed"].mean().mul(1000).round(1)
lang_miss = qa.groupby("customer_language")["miss"].mean().mul(100).round(1)
out(f"  STRs per 1,000 alerts: english {lang_str['english']}  other {lang_str['other']}")
out(f"  QA miss %: english {lang_miss['english']}  other {lang_miss['other']}")
w = (a.groupby(["scenario", "customer_language"])["str_filed"].mean().mul(1000)
     .round(1).unstack())
wn = a.groupby(["scenario", "customer_language"]).size().unstack()
out("  STRs per 1,000 alerts within each scenario:")
for s in w.index:
    out(f"    {s:22s} english {w.loc[s,'english']:5} (n={wn.loc[s,'english']:,})"
        f"   other {w.loc[s,'other']:5} (n={wn.loc[s,'other']:,})")
lmix = a.groupby("customer_language")["scenario"].apply(lambda x: round(100 * x.isin(COMPLEX).mean(), 1))
out(f"  share of complex alerts: english {lmix['english']}%  other {lmix['other']}%")
S["f6_language"] = {"str_per_1000": lang_str.to_dict(), "qa_miss_pct": lang_miss.to_dict(),
                    "str_within_scenario": w.to_dict(orient="index"),
                    "complex_share_pct": lmix.to_dict()}

# ---------------------------------------------------------------------------
out("\nF7  CUSTOMERS: hours an account stays restricted")
r = a[a["account_restricted"] == 1]
rh = r.groupby("period")["restriction_hours"].agg(["mean", "median", "size"]).round(1)
out("  filter: account_restricted == 1")
out(f"  before: mean {rh.loc['before','mean']}h, median {rh.loc['before','median']}h (n={rh.loc['before','size']:,})")
out(f"  after:  mean {rh.loc['after','mean']}h, median {rh.loc['after','median']}h (n={rh.loc['after','size']:,})")
S["f7_restriction_hours"] = {"before_mean": rh.loc['before','mean'], "after_mean": rh.loc['after','mean'],
                             "before_median": rh.loc['before','median'], "after_median": rh.loc['after','median']}

# ---------------------------------------------------------------------------
out("\nF8  ACCESSIBILITY: restriction hours when an RFI is sent, by language")
rf = a[(a["rfi_sent"] == 1) & (a.period == "after")]
rl = rf.groupby("customer_language")["restriction_hours"].agg(["mean", "size"]).round(1)
out("  filter: rfi_sent == 1 and decided_date >= 2025-04-01")
out(f"  english {rl.loc['english','mean']}h (n={rl.loc['english','size']:,})"
    f"   other {rl.loc['other','mean']}h (n={rl.loc['other','size']:,})")
S["f8_rfi_hours_after"] = {"english": rl.loc['english','mean'], "other": rl.loc['other','mean'],
                           "n_english": int(rl.loc['english','size']), "n_other": int(rl.loc['other','size'])}

# ---------------------------------------------------------------------------
out("\nF9  A FALSE PATTERN: tenure")
qa2 = qa.copy()
qa2["new"] = qa2["tenure_months"] < 12
t = qa2[qa2.period == "after"].groupby("new")["miss"].mean().mul(100).round(1)
out("  filter: qa_sampled == 1, after target, tenure_months < 12 vs >= 12")
out(f"  under 12 months {t[True]}%   12+ months {t[False]}%")
v = qa2[(qa2.period == "after") & (qa2.team == "vendor")].groupby("new")["miss"].agg(["mean", "size"])
out(f"  within the vendor team only: under 12 months {100*v.loc[True,'mean']:.1f}% (n={v.loc[True,'size']})"
    f"   12+ months {100*v.loc[False,'mean']:.1f}% (n={v.loc[False,'size']})")
S["f9_tenure_after"] = {"under12_pct": t[True], "over12_pct": t[False],
                        "vendor_under12_pct": round(100*v.loc[True,'mean'],1),
                        "vendor_over12_pct": round(100*v.loc[False,'mean'],1)}

# ---------------------------------------------------------------------------
# Team-level monthly series for the page (no figure about fewer than 3 people)
m = qa.assign(month=qa["decided_date"].str[:7]).groupby(["month", "team"])["miss"] \
      .agg(["mean", "size"]).reset_index()
S["monthly_qa_miss_pct"] = [
    {"month": r.month, "team": r.team, "pct": round(100 * r["mean"], 1), "n": int(r["size"])}
    for _, r in m.iterrows()]
ms = a.assign(month=a["decided_date"].str[:7]).groupby("month").agg(
    str_rate=("str_filed", "mean"), n=("str_filed", "size"),
    analysts=("analyst_id", "nunique"))
S["monthly_str_per_1000"] = [
    {"month": k, "rate": round(1000 * r.str_rate, 1), "n": int(r.n), "analysts": int(r.analysts)}
    for k, r in ms.iterrows()]
S["people_per_team"] = a.groupby("team")["analyst_id"].nunique().to_dict()
S["privacy_rule"] = "No figure is shown for fewer than 3 analysts or fewer than 3 alerts."

with open("analysis_output.txt", "w") as f:
    f.write("\n".join(L) + "\n")
with open("summary.json", "w") as f:
    json.dump(S, f, indent=2, default=float)
print("\nSaved analysis_output.txt and summary.json")
