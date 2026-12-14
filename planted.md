# Planted rules (sealed 14 Dec 2026, before analysis). FICTITIOUS firm, SYNTHETIC data.

Quillmoor is fictitious. These are the rules generate.py (SEED 2026) uses to
build its world. They are my theory of how people behave, written as code.
Do not edit after committing; any change goes below as a dated amendment.

## Planted rules

P1 From 1 Apr 2025 the 45-a-day target raises alerts reviewed per analyst-day
   from about 31 to about 45. The working day does not get longer, so each
   alert gets about 30% less time. (Theory: goal displacement; Goodhart's law;
   Taylor's output-per-worker logic.)

P2 After the target, the outsourced vendor team (paid per alert) stops giving
   complex alerts more time: it shares its day almost evenly across alerts
   (time weight = minutes needed ^ 0.5, not ^ 1). The in-house team keeps time
   in proportion to what each alert needs. (Theory: metric gaming under a
   per-unit contract.)

P3 A mis-tuned rapid_movement rule runs from 2 to 22 Feb 2026 and adds about
   28 extra alerts per analyst-day, almost all noise (0.5% truly suspicious).
   (Reasoning: a badly configured monitoring rule floods the queue; my what-if.)

P4 Requests for information (RFIs) are sent in English only. Customers who use
   the app in another language take about 3 days to reply on average; English
   users about 1 day. (Reasoning: a written request in a second language is
   harder to act on. Accessibility / cultural difference.)

P5 Before the target a backlog makes alerts wait about 4 days on average before
   a decision; after it, about 18 hours. (Reasoning: the target was introduced
   to clear the backlog, and it does. This rule can work AGAINST my hunch:
   faster decisions can help most customers.)

## Realism (mechanisms, not findings)

R0  Minutes a careful review needs: sanctions_name_match 6, rapid_movement 8,
    unusual_inflow 10, high_risk_corridor 18, structuring 22. Share truly
    suspicious (hidden, never written to file): 2%, 4%, 5%, 12%, 14%.
R1  Each analyst has 420 productive minutes a day, shared across that day's
    alerts, so busy days leave less time per alert for every scenario.
R2  Tenure: in-house analysts 12 to 96 months; vendor analysts 1 to 18 months.
R3  Random variation in time spent (lognormal, sigma 0.35).
R4  Alerts per analyst-day vary randomly (Poisson).
R5  Assignment: in-house gets mostly complex scenarios, vendor mostly simple
    ones (mixes in the data card).
R6  Each analyst works on a random ~5 days in 7.
R7  The chance of spotting a truly suspicious alert = 0.95 x (1 - e^(-2 x time
    spent / time needed)). 1% of non-suspicious alerts are escalated anyway.
    TENURE HAS NO EFFECT on detection in this world.
R8  An escalated, truly suspicious alert becomes an STR 60% of the time.
R9  Customer segment depends on scenario (corridor alerts are 95% remitters).
    Customer language depends ONLY on segment (remitters 22% other language,
    domestic 4%, business 3%). LANGUAGE HAS NO EFFECT on risk, detection or STR.
R10 60% of sanctions, corridor and structuring alerts restrict the account
    while under review; 30% of restricted alerts need an RFI. Restriction hours
    = waiting time + review time + RFI reply time (if any).
R11 QA re-checks a random 8% of cleared alerts. It spots 90% of wrongly cleared
    alerts and wrongly flags 0.5% of correctly cleared ones.
R12 Dirty values: 100 scenario names in UPPER CASE, 50 negative minutes_spent.
R13 voices.csv: 200 fictitious customer comments on restricted alerts
    (negative templates if restricted > 72 hours; language complaints only for
    other-language customers) and 100 fictitious comments from the IN-HOUSE
    staff pulse survey (worried templates after the target). The vendor team
    was never surveyed.
