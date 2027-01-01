# Data decisions

Every choice that changes which rows or labels the model sees. Newest last.

| Date | Decision | Why | Effect (from reports/progress.csv) |
| --- | --- | --- | --- |
| 2026-12-25 | Use RCDATE as the recall date | Date when NHTSA received recall report | None, it was already used |
| 2026-12-25 | Label window of 180 days | Day 7 decision: 848 recalled pairs | None |
| 2026-12-25 | Mapped recall model names to complaint names | increase the match recall % | It rose from 78% to 79% |
| 2026-12-26 | Merged POWER TRAIN into ENGINE | to increase matching component | base_rate_pct and ceiling_pct increases |

Decision made from Auditing the recall records:

1. Reporting: there are 13730 campaigns reported.
2. Small recalls: there are around 14369 recall pairs that are under the size of 1000.
3. Multi-part campaigns: There are around 1496 campaigns that have more the one component.

Features use the date a complaint became public, not the failure date.

Score to beat: `n_90d` at **5.4% Precision@20** in the validation year. While random: 2%.

Live baseline: n_180d, PRIOR 50. Precision@20 in the validation period: 5.0% for complaint count, against 7.9% for the best new score (growth_score) and 2.0% for a random pick. Chosen because no score beat the count by more than 3 points, the margin that 240 picks (12 months of 20) can reliably tell apart from luck, so I kept the simplest. growth_score came closest (+2.9 points) and goes into week 4 as a feature.

- PRIOR 50 was chosen on the training months, but the shrunk ratio stayed between 2.2% and 3.6% there for every PRIOR tried. It ended up no better than the count in the validation period, at 5.0%.
- Statistical surprise is not the same as a recall. Benjamini-Hochberg flagged about 448 signals a month, but only 2.1% of them were recalled, about the same as the 2.0% base rate. The flag shows unusual complaint volume, not recall risk, so the list stays a ranked top 20 rather than "everything flagged".
