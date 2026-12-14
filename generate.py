"""
generate.py - builds the SYNTHETIC dataset for Quillmoor, a FICTITIOUS firm.

Nothing here describes a real firm, person or customer.
Every rule that makes one group, period or case type differ from another is
listed in planted.md (P = planted rule, R = realism mechanism) and marked
below with the same label.

Run:  python generate.py      (writes data/alerts.csv, data/analysts.csv,
                               data/voices.csv and prints counts + seed)
"""
import os
import numpy as np
import pandas as pd

SEED = 2026
rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------------------
# ANCHORS (real, published figures; see anchors.md for page and date read)
# ---------------------------------------------------------------------------
ANCHORS = {
    # A1 SWIFT-funded TM study: false-positive rates c.70-95%;
    #    Columbia SIPA white paper: 90-95%. World target: ~94% cleared.
    "false_positive_share": 0.94,
    # A2 SWIFT-funded TM study: alert-to-STR conversion 2-10%. World target: ~3%.
    "alert_to_str": 0.03,
    # A3 CSO Census 2022: 12% of residents are non-Irish citizens.
    #    Assumption: 12% of customers use the app in a language other than English.
    "other_language_share": 0.12,
}

START = pd.Timestamp("2025-01-01")
END = pd.Timestamp("2026-06-30")
TARGET_DATE = pd.Timestamp("2025-04-01")          # 45-a-day target starts
FLOOD_START = pd.Timestamp("2026-02-02")          # P3 mis-tuned rule goes live
FLOOD_END = pd.Timestamp("2026-02-22")            # P3 rule fixed (inclusive)

SCENARIOS = ["sanctions_name_match", "rapid_movement", "unusual_inflow",
             "high_risk_corridor", "structuring"]
# R0 minutes a careful review needs, by scenario
NEED_MIN = {"sanctions_name_match": 6, "rapid_movement": 8, "unusual_inflow": 10,
            "high_risk_corridor": 18, "structuring": 22}
# R0 share of alerts that are truly suspicious (latent; never written to file)
TRUE_RISK = {"sanctions_name_match": 0.02, "rapid_movement": 0.04,
             "unusual_inflow": 0.05, "high_risk_corridor": 0.12,
             "structuring": 0.14}
# R5 case assignment: in-house gets the complex mix, vendor the simple mix
MIX = {
    "in_house": [0.12, 0.18, 0.20, 0.28, 0.22],
    "vendor":   [0.33, 0.38, 0.20, 0.06, 0.03],
}

WORK_MINUTES = 420         # R1 productive minutes in an analyst's day
DAILY_MEAN_BEFORE = 31     # alerts per analyst-day before the target
DAILY_MEAN_AFTER = 45      # P1 alerts per analyst-day once the target applies
FLOOD_EXTRA = 28           # P3 extra rapid_movement alerts per analyst-day
FLOOD_EXTRA_RISK = 0.005   # P3 the mis-tuned rule's alerts are almost all noise


def make_analysts():
    # R2 in-house analysts have longer tenure than vendor analysts
    rows = []
    for i in range(5):
        rows.append(("A%03d" % (i + 1), "in_house", int(rng.integers(12, 97))))
    for i in range(7):
        rows.append(("A%03d" % (i + 6), "vendor", int(rng.integers(1, 19))))
    return pd.DataFrame(rows, columns=["analyst_id", "team", "tenure_months"])


def make_alerts(analysts):
    days = pd.date_range(START, END, freq="D")
    parts = []
    for _, a in analysts.iterrows():
        team = a["team"]
        # R6 each analyst works about 5 days in 7, on random days
        works = rng.random(len(days)) < 5 / 7
        for d in days[works]:
            after = d >= TARGET_DATE
            in_flood = FLOOD_START <= d <= FLOOD_END
            n = rng.poisson(DAILY_MEAN_AFTER if after else DAILY_MEAN_BEFORE)
            scen = rng.choice(SCENARIOS, size=n, p=MIX[team])
            flood_flag = np.zeros(n, dtype=bool)
            if in_flood:  # P3
                k = rng.poisson(FLOOD_EXTRA)
                scen = np.concatenate([scen, np.repeat("rapid_movement", k)])
                flood_flag = np.concatenate([flood_flag, np.ones(k, dtype=bool)])
                n += k
            if n == 0:
                continue
            need = np.array([NEED_MIN[s] for s in scen], dtype=float)
            # P2 after the target, the vendor (paid per alert) gives every alert
            # nearly the same time whatever it needs (weight = need ** 0.5);
            # in-house analysts keep time proportional to need (weight = need)
            alpha = 0.5 if (team == "vendor" and after) else 1.0
            w = need ** alpha
            # R1 the working day is shared across the day's alerts, so busy
            # days leave less time per alert for every scenario
            minutes = WORK_MINUTES * w / w.sum()
            minutes = minutes * rng.lognormal(0, 0.35, n)   # R3 noise
            parts.append(pd.DataFrame({
                "decided_date": d, "scenario": scen, "team": team,
                "analyst_id": a["analyst_id"], "minutes": minutes,
                "need": need, "flood_rule": flood_flag,
            }))
    df = pd.concat(parts, ignore_index=True)
    n = len(df)

    # R0 latent truth (not written to the file)
    risk = df["scenario"].map(TRUE_RISK).to_numpy()
    risk = np.where(df["flood_rule"], FLOOD_EXTRA_RISK, risk)
    truly_suspicious = rng.random(n) < risk

    # R7 chance of spotting a truly suspicious alert grows with time spent
    # relative to time needed; tenure has NO effect on detection
    ratio = df["minutes"].to_numpy() / df["need"].to_numpy()
    p_detect = 0.95 * (1 - np.exp(-2.0 * ratio))
    caught = truly_suspicious & (rng.random(n) < p_detect)
    false_escalation = (~truly_suspicious) & (rng.random(n) < 0.01)  # R7
    escalated = caught | false_escalation
    # R8 an escalated, truly suspicious alert becomes an STR 60% of the time
    str_filed = caught & (rng.random(n) < 0.60)

    # Customer segment depends on scenario (R9); language depends ONLY on
    # segment (R9). Language has NO effect on risk, detection or STR.
    seg = np.empty(n, dtype=object)
    s = df["scenario"].to_numpy()
    u = rng.random(n)
    corridor = s == "high_risk_corridor"
    struct = s == "structuring"
    other = ~(corridor | struct)
    seg[corridor] = np.where(u[corridor] < 0.95, "remitter", "domestic")
    seg[struct] = np.select([u[struct] < 0.50, u[struct] < 0.85],
                            ["remitter", "domestic"], "business")
    seg[other] = np.select([u[other] < 0.35, u[other] < 0.90],
                           ["remitter", "domestic"], "business")
    p_other_lang = np.select([seg == "remitter", seg == "domestic"],
                             [0.22, 0.04], 0.03)
    lang = np.where(rng.random(n) < p_other_lang, "other", "english")

    # Waiting time from alert creation to decision (hours)
    # P5 before the target a backlog makes alerts wait about 4 days;
    # after it, about 18 hours
    # P3 during the flood and the 7 days after it, waits rise to about 3 days
    d = df["decided_date"]
    after = (d >= TARGET_DATE).to_numpy()
    flood_wait = ((d >= FLOOD_START) &
                  (d <= FLOOD_END + pd.Timedelta(days=7))).to_numpy()
    mean_wait = np.where(after, 18.0, 96.0)
    mean_wait = np.where(flood_wait, 72.0, mean_wait)
    wait_h = rng.gamma(2.0, mean_wait / 2.0)
    created = d - pd.to_timedelta(np.floor(wait_h / 24), unit="D")

    # Account restrictions (R10): accounts are restricted while sanctions,
    # corridor and structuring alerts are reviewed (60% of those alerts)
    restrictable = np.isin(s, ["sanctions_name_match", "high_risk_corridor",
                               "structuring"])
    restricted = restrictable & (rng.random(n) < 0.60)
    # R10 30% of restricted alerts need a request for information (RFI)
    rfi = restricted & (rng.random(n) < 0.30)
    # P4 RFIs are sent in English only: customers who use the app in another
    # language take about 3 days to reply, English users about 1 day
    rfi_reply = np.where(lang == "other", rng.gamma(2.0, 36.0, n),
                         rng.gamma(2.0, 12.0, n))
    restriction_h = np.where(restricted,
                             wait_h + df["minutes"].to_numpy() / 60
                             + np.where(rfi, rfi_reply, 0.0), 0.0)

    # R11 QA re-checks a random 8% of cleared alerts; it spots 90% of
    # wrongly cleared alerts and wrongly flags 0.5% of correct ones
    cleared = ~escalated
    qa = cleared & (rng.random(n) < 0.08)
    missed = truly_suspicious & cleared
    qa_flag = np.where(missed, rng.random(n) < 0.90, rng.random(n) < 0.005)
    qa_result = np.where(qa, np.where(qa_flag, "should_have_escalated",
                                      "agree"), "")

    out = pd.DataFrame({
        "created_date": created.dt.strftime("%Y-%m-%d"),
        "decided_date": d.dt.strftime("%Y-%m-%d"),
        "scenario": s,
        "customer_segment": seg,
        "customer_language": lang,
        "team": df["team"],
        "analyst_id": df["analyst_id"],
        "minutes_spent": df["minutes"].round(1),
        "decision": np.where(escalated, "escalated", "cleared"),
        "str_filed": str_filed.astype(int),
        "account_restricted": restricted.astype(int),
        "rfi_sent": rfi.astype(int),
        "restriction_hours": np.round(restriction_h, 1),
        "qa_sampled": qa.astype(int),
        "qa_result": qa_result,
    })
    # Shuffle row order so the file is not grouped by analyst, then sort by date
    out = out.sample(frac=1.0, random_state=SEED).sort_values(
        "decided_date", kind="stable").reset_index(drop=True)

    # R12 a few dirty values for the preparation step to find and count
    dirty = rng.choice(n, size=150, replace=False)
    out.loc[dirty[:100], "scenario"] = out.loc[dirty[:100], "scenario"].str.upper()
    out.loc[dirty[100:], "minutes_spent"] = -out.loc[dirty[100:], "minutes_spent"]

    out.insert(0, "alert_id", ["AL%06d" % (i + 1) for i in range(n)])
    return out


def make_voices(alerts):
    """R13 fictitious comments, chosen from templates by rule (no real words).
    Customer comments only on restricted alerts; long restrictions get the
    negative templates. Staff comments come from the IN-HOUSE pulse survey only:
    the vendor team was never surveyed (the missing voice, by design)."""
    cust_long = [
        "My account was frozen for days and nobody told me why.",
        "I could not send money home this week. I had no explanation.",
        "I got an email asking for documents but I did not understand what it wanted.",
        "Four days without access to my own money is not acceptable.",
    ]
    cust_long_other = [
        "The email was only in English and I did not understand what to send.",
        "I asked for help in my language and got the same English message again.",
    ]
    cust_short = [
        "My account was restricted briefly but it was sorted the same day.",
        "Quick check, no problem, thanks for explaining.",
        "A bit annoying but resolved fast.",
    ]
    staff_after = [
        "Forty-five a day means I skim the long cases. I know I do.",
        "The structuring cases need time we do not have any more.",
        "Hitting the number is what gets noticed, not catching something.",
        "I would flag more if I was not watching the counter.",
        "Backlog is gone, which is good. But I worry about what we clear.",
    ]
    staff_before = [
        "The backlog is huge and customers are waiting days.",
        "We spend ages on cases that turn out to be nothing.",
        "I feel like we never catch up.",
    ]
    rows = []
    restricted = alerts[alerts["account_restricted"] == 1]
    pick = restricted.sample(n=200, random_state=SEED)
    for _, r in pick.iterrows():
        if r["restriction_hours"] > 72:
            pool = cust_long + (cust_long_other if r["customer_language"] == "other" else [])
        else:
            pool = cust_short
        rows.append((r["alert_id"], "customer", pool[rng.integers(len(pool))]))
    inhouse = alerts[alerts["team"] == "in_house"].sample(n=100, random_state=SEED + 1)
    for _, r in inhouse.iterrows():
        pool = staff_after if r["decided_date"] >= "2025-04-01" else staff_before
        rows.append((r["alert_id"], "in_house_staff_pulse", pool[rng.integers(len(pool))]))
    v = pd.DataFrame(rows, columns=["alert_id", "source", "comment"])
    v["label"] = "fictitious"
    return v


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    analysts = make_analysts()
    alerts = make_alerts(analysts)
    voices = make_voices(alerts)
    alerts.to_csv("data/alerts.csv", index=False)
    analysts.to_csv("data/analysts.csv", index=False)
    voices.to_csv("data/voices.csv", index=False)
    print("SEED", SEED)
    for name, t in [("alerts", alerts), ("analysts", analysts), ("voices", voices)]:
        print(f"data/{name}.csv: {len(t):,} rows x {t.shape[1]} columns")
    print("SYNTHETIC data. Quillmoor is fictitious.")
