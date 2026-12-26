# Data decisions

Every choice that changes which rows or labels the model sees. Newest last.

| Date | Decision | Why | Effect (from reports/progress.csv) |
| --- | --- | --- | --- |
| 2026-12-25 | Use RCDATE as the recall date | Date when NHTSA received recall report | None, it was already used |
| 2026-12-25 | Label window of 180 days | Day 7 decision: 848 recalled pairs | None |
| 2026-12-25 | Mapped recall model names to complaint names | increase the match recall % | It rose from 78% to 79% |
| 2026-12-26 | Merged POWER TRAIN into ENGINE | to increase matching component | base_rate_pct and ceiling_pct increases |
