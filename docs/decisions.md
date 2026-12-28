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

Score to beat: `n_90d` at **6.3% Precision@20** in the validation year. While random: 2.8%.
