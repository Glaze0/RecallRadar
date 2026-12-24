# RecallRadar

An early-warning system that ranks which vehicle defects are likely to be recalled in the next 180 days.

**Status:** week 1 of 8. Data pipeline finished, model in progress.

## The problem

Car quality teams can investigate only a few complaint patterns each week.
RecallRadar will tell them which ones to open first.

## The data

- [N] public complaints from NHTSA, the US vehicle safety regulator, 2015 to today
- [N] recall records, 2010 to today
- Refreshed daily by NHTSA, no login needed

## What complaints look like before a recall

![Engine complaints before the April 2025 GM recall](reports/gm_l87.png)

[One sentence: what the chart shows and how many days of warning there were.]

## What I know so far

- Out of [N] signals, [X]% were followed by a recall within 180 days.
- [Y]% of recalled vehicle parts had at least 3 complaints beforehand. That is the ceiling for this approach.
- Counting rows instead of incidents would overstate complaints by [Z]%.

## How to run it

    pip install -r requirements.txt
    python src/download.py
    python src/build_tables.py
    python -m pytest
    python src/build_signals.py

## Limits

Complaints are unverified reports from owners. A signal is not proof of a defect.
There is no count of vehicles on the road, so popular cars naturally get more complaints.

## Next

Publish weekly predictions before the outcomes are known, then train and compare models.
