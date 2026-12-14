"""
check_world.py - checks the SYNTHETIC Quillmoor world before trusting it.
Quillmoor is fictitious. Run after generate.py:  python check_world.py
Prints the checks and saves them to checks.txt.
"""
import pandas as pd

lines = []
def out(s=""):
    print(s)
    lines.append(str(s))

a = pd.read_csv("data/alerts.csv")
an = pd.read_csv("data/analysts.csv")
v = pd.read_csv("data/voices.csv")

out("CHECK 1  Row and column counts")
for name, t in [("alerts.csv", a), ("analysts.csv", an), ("voices.csv", v)]:
    out(f"  {name}: {len(t):,} rows x {t.shape[1]} columns")
out(f"  Main table has at least 50,000 rows: {len(a) >= 50000}")

out("\nCHECK 2  Anchors: value in the data next to the published figure")
out(f"  A1 alerts cleared (false positives): {(a['decision']=='cleared').mean():.1%}"
    "   (source: c.70-95% SWIFT study; 90-95% Columbia SIPA)")
out(f"  A2 alerts ending in an STR: {a['str_filed'].mean():.1%}"
    "   (source: 2-10% SWIFT study)")
out(f"  A3 other-language customers: {(a['customer_language']=='other').mean():.1%}"
    "   (source: 12% non-Irish citizens, CSO Census 2022)")

out("\nCHECK 3  Impossible or dirty values (expected: R12 in planted.md)")
valid = {"sanctions_name_match", "rapid_movement", "unusual_inflow",
         "high_risk_corridor", "structuring"}
out(f"  scenario values not in the allowed list: {(~a['scenario'].isin(valid)).sum()}")
out(f"  negative minutes_spent: {(a['minutes_spent'] < 0).sum()}")
out(f"  negative restriction_hours: {(a['restriction_hours'] < 0).sum()}")
out(f"  decided_date outside 2025-01-01..2026-06-30: "
    f"{((a['decided_date'] < '2025-01-01') | (a['decided_date'] > '2026-06-30')).sum()}")
out(f"  created after decided: {(a['created_date'] > a['decided_date']).sum()}")
out(f"  STR filed on a cleared alert: {((a['str_filed']==1) & (a['decision']=='cleared')).sum()}")
out(f"  voices not labelled fictitious: {(v['label'] != 'fictitious').sum()}")
out(f"  analyst_id in alerts but not in analysts.csv: "
    f"{(~a['analyst_id'].isin(an['analyst_id'])).sum()}")

out("\nCHECK 4  Privacy: smallest number of PEOPLE behind each grouping I plan to show")
out(f"  analysts per team: {a.groupby('team')['analyst_id'].nunique().to_dict()}")
out("  (Any figure must cover at least 3 people. Per-analyst figures cover 1 person,")
out("   so the app shows team-level figures only.)")
out(f"  smallest alert count in team x scenario x language: "
    f"{a.groupby(['team','scenario','customer_language']).size().min()}")

with open("checks.txt", "w") as f:
    f.write("\n".join(lines) + "\n")
print("\nSaved to checks.txt")
