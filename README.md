# RecallRadar

An early-warning system that ranks which vehicle defects are likely to be recalled in the next 180 days.

**Status:** week 2 of 8. Data audited and leakage-tested; model next.

## The problem

Car quality teams can investigate only a few complaint patterns each week.
RecallRadar will tell them which ones to open first.

## The data

- 1120665 public complaints from NHTSA, the US vehicle safety regulator, 2015 to today
- 222675 recall records, 2010 to today
- Refreshed daily by NHTSA, no login needed

## What complaints look like before a recall

![Engine complaints before the April 2025 GM recall](reports/gm_l87.png)

Before 2025 there were very few recalls were filed, but after 2025 it increased significantly, As investigation were opened on January 2025 which gave a 90 days of warning before recalls were filed.

## What I know so far

- Out of 248048 signals, 2.13% were followed by a recall within 180 days.
- 68.6% of recalled vehicle parts had at least 3 complaints beforehand. That is the ceiling for this approach.
- Counting rows instead of incidents would overstate complaints by 40.2%.

## How to run it

    pip install -r requirements.txt
    python src/download.py
    python src/build_tables.py
    python -m pytest
    python src/build_signals.py

## Data quality checks

- Matched 48 recall model names to complaint names. Recalls that join to complaints rose from 78% to 79%.
- Checked component groups against complaints filed before real recalls, and kept 40 change(s).
- 90% of recall campaigns were pushed for by NHTSA. Recalls of fewer than 1000 vehicles rarely had complaints first.
- A leakage test rebuilds each snapshot with future data deleted. A planted failure-date leak would have raised Precision@20 by 2 points.
- Every change and its effect is logged in [docs/decisions.md](docs/decisions.md).

## Score to beat

The best simple rule, n_90d, reached 6.3% Precision@20 in the validation year, against 2.8% for a random pick.
![Precision@20 of simple rules](reports/simple_rules_p20.png)

## Limits

Complaints are unverified reports from owners. A signal is not proof of a defect.
There is no count of vehicles on the road, so popular cars naturally get more complaints.

## Next

Publish weekly predictions before the outcomes are known, then train and compare models.
