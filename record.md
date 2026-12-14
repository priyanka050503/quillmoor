# The Quillmoor record (FICTITIOUS)

Everything below is fictitious, written by me for a fictitious firm and
consistent with the synthetic data. No real person's words are used or imitated.
Labels: what the data records is OBSERVED (in my world); what people wrote
here is CLAIMED.

## R1. CEO update to all staff, 2 June 2025 (fictitious)
> "Two months into the 45-a-day standard, the backlog is gone. We are
> reviewing alerts faster than ever, with no loss of quality. Customers are
> getting their accounts back sooner. This is what a high-performance
> financial crime function looks like."

## R2. Vendor quarterly service review, 15 January 2026 (fictitious)
> "Our team's QA error rate is a third of the in-house team's (1.0% against
> 3.0%). Given that result, we propose raising the standard to 55 alerts per
> analyst per day for our team from 1 April 2026, at the same price per alert."

## R3. Financial Crime policy note FC-07, 1 April 2025 (fictitious)
> "Each analyst will review a minimum of 45 alerts per working day. Quality is
> monitored by QA, which re-checks a random sample of cleared alerts. Requests
> for information to customers are sent using the standard English template."

## R4. In-house staff pulse survey, comments (fictitious; full set in data/voices.csv)
Comments are tied to alert IDs in voices.csv and labelled "fictitious".
Examples, with location:
- voices.csv, source = in_house_staff_pulse, after 1 Apr 2025:
  "Forty-five a day means I skim the long cases. I know I do." (alert_id AL146967)
- "The structuring cases need time we do not have any more." (AL058543)
- "Hitting the number is what gets noticed, not catching something." (AL091411)

## R5. Customer comments (fictitious; full set in data/voices.csv)
- voices.csv, source = customer, restriction_hours > 72, customer_language = other:
  "The email was only in English and I did not understand what to send." (AL005221)
- "I asked for help in my language and got the same English message again." (AL021328)
- restriction_hours <= 72: "My account was restricted briefly but it was
  sorted the same day." (AL192636)

## The missing voice
The pulse survey covers the in-house team only. The vendor's 7 analysts,
the least powerful people in this decision, were never asked. Their absence
hides whether the target feels the same from inside a per-alert contract.
