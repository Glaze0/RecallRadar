# Notes

## Day 1: what the fields mean

- ODINO (2): the incident number. One incident can fill several rows.
- MAKETXT (4): the brand or manufacturer name of the vehicle.
- MODELTXT (5): the model name of the vehicle.
- YEARTXT (6): model year. 9999 means unknown.
- CRASH (7): vehicle involved in a crash, 'Y' or 'N'.
- FAILDATE (8): date of incident/failure (YYYYMMDD).
- FIRE (9): the vehicle involved in a fire 'Y' or 'N'.
- COMPDESC (12): specific component's description.
- DATEA (16): date added on the file (YYYYMMDD).
- LDATE (17): date when the complaint wasa received by NHTSA (YYYYMMDD).
- MILES (18): vehicle's milage at the time of failure.
- CDESCR (20): description of the complaint.

The complaints table has around **1120665** rows, while the recalls table has **222675** rows

### Three things that were surprising about the story of the complaints

- Some of the story feels repetative, it might be due to having the same car model and facing the same problem.
- the electric cars seems to have a lot of problems with the car's system being reset at any time automatically.
- there are many complaint with no meaningful written complaint story.

## Day 2: SQL Answers

- **Question 1. How many complaints arrive each month?**
A normal month has about _5545 complaints_. The biggest jump was in September 2017 to October 2017 of 2085.
- **Question 2. Which component is growing fastest?**
_VISIBILITY/WIPER_ grew fastest, from 378 to 530 complaints in 90 days.
- **Question 3. How many incidents appear under more than one component?**
Counting rows instead of incidents would overstate complaints by _40.4%_.
- **# Question 4. How late do complaints appear in the public file?**
“Half of complaints appear _on the same day they are received_, but the slowest 1% take 99 days or more.”
- **Question 5. For each make, which model has the most complaints?**
the car that has most percentage of complaints to make is Make: _Fiat_, Model:_500_.
this does not show which car is worst. Popular cars get more complaints because more people own them.

## Day: 4 Complaint before Recall

- Complaints doubled in **April of 2023**, **725** days before the recall.
- taking only 20 of the complaint of the car before the recall initiated on 2025-04-24, and found **18 of 20** clearly describe this engine failing .

## Day: 5 Standardizing the complaint column

Some Component that were hard to sort:

- I put BACK OVER PREVENTION in VISIBILITY because the stories are about rear cameras.
- I put CHILD SEAT in SEATS because the stories were about seats.
- I put TRAILER HATCHES in EQUIPMENT because these are a part of a car.
- I put ELECTRONICS STABILITY CONTROL (ESC) in BRAKES because the stories were about vehicle's braking.
- I put I SUSPECT THE CAR SEAT IS COUNTERFEIT in SEATS because the stories were about the seats.

## Day: 6 Main Query

Signals and base rate
| signal_rows | base_rate_pct | recalled_pairs |
|      248048 |          2.13 |           1352 |

Coverage ceiling
| recalled_pairs | visible_pairs | ceiling_pct |
|          54122 |          1351 |         2.5 |

Recalled models never seen in complaints
|         make |             model | recalls |
|        ALTEC |     AERIAL DEVICE |      90 |
|        ALTEC |    DIGGER DERRICK |      56 |
|      PREVOST |             X3-45 |      51 |
|        E-ONE |        CYCLONE II |      44 |
|       PIERCE |          ENFORCER |      42 |
|    PETERBILT |               367 |      41 |
|        VOLVO |               VHD |      38 |
| SPARTAN FIRE |         METROSTAR |      37 |
|     NOVA BUS |         LFS ARTIC |      37 |
|        E-ONE |           TYPHOON |      35 |
| SPARTAN FIRE |         GLADIATOR |      35 |
|   MICRO BIRD |    G5 TRANSIT BUS |      33 |
|    VOLVO BUS |              9700 |      32 |
|          MCI |             D4505 |      31 |
|    BLUE BIRD |VISION TRANSIT BUS |      30 |
|      AUTOCAR |            LEGEND |      29 |
|   MICRO BIRD |  MB II SCHOOL BUS |      29 |
|          MCI |             D4500 |      28 |
|       IC BUS |                RE |      27 |
|INTERNATIONAL |                HX |      27 |

## Day: 7 Decide, Write it up, and publish

Rows in each group:
component             n_recalls  Decision

EQUIPMENT                 2861      Go
ELECTRICAL                2052      Go
BRAKES                    1202      Go
STRUCTURE                 1006      Go
AIR BAGS                   861      Go
POWER TRAIN                790      Go
FUEL SYSTEM                774      Go
ENGINE                     736      Go
STEERING                   727      Go
SUSPENSION                 719      Go
EXTERIOR LIGHTING          704      Go
VISIBILITY                 675      Go
SEATS                      505      Go
SEAT BELTS                 481      Go
TIRES                      332      Go
LATCHES                    245  Go Carefully
PARKING BRAKE              181  Go Carefully
WHEELS                     175  Go Carefully
SPEED CONTROL              109  Go Carefully
DRIVER ASSISTANCE           95  Widen First
HYBRID AND EV               58  Widen First
COMMUNICATION               11  Widen First
INTERIOR                    11  Widen First

## Date: 8 Setup the Week

The Dates gives in the raw data:

- ODATE       Date when Manufacturer Notified the Owners
- RCDATE      Date When Part 573 Defect/Noncompliance Report was Received
- DATEA       Date when the Record was Created

## Date: 11 Audit the recall records

- Question 1. How many recalls were there each year?
 NHTSA reported 891 recalls covering 29.3 million vehicles in 2025. while in 2024 there were 950 recalls covering 29.3 million vehicles.

- Question 2. How many rows does one campaign have?
 a 21V058000 campaign had around 18662 rows covering 97 models that started in the year of 2016 to 2021.

- Question 3. Who started each recall?
According to the NHRSA report around 90.1% of the recall were initiated by MFR, 9.0% by ODI and 0.8% by OVSC

- Question 4. Do the dates make sense?
Yes there is a clear date difference between the complaints and the recall dates given in the NHTSA report.

- Question 5. How many campaigns name more than one part?
There are around 1496 campaigns that have more the one component.

- Question 6. Do small recalls ever get complaints first?
the recall size of under 1000 have 14369 recall pairs and only 0.3% of the recall had complaints before.

## Day: 13 Base Model

Score to beat: `n_90d` at **5.4% Precision@20** in the validation year. While Random: 2%.

## Day: 15 Findout why the ration scored zero

| | All signals | Top 20 by count | Top 20 by ratio |
| --- | --- | --- | --- |
| Median `vehicle_total` | 24 | 115.5 | 14 |
| % with every complaint on one part | 1.7 | 0.0 | 7.9 |
| % recalled | 2.0 | 5.0 | 0.4 |

### What fills each top 20 (validation period)

- **Count picks large vehicles.** The median vehicle in its top 20 had 115.5 complaints, nearly 5 times the 24 for all signals. It caught recalls at 5.0%, 2.5 times the base rate.
- **Ratio leans towards smaller vehicles.** The median was 14 complaints, below the 24 for all signals. Vehicles with every complaint on one part are 4 to 5 times more common in its top 20 (7.9% against 1.7%). But they are still fewer than 1 in 10, so they don't explain the result on their own.
- **Ratio caught fewer recalls than a random pick:** 0.4%, against a 2.0% base rate. That's 1 hit in 240 picks. `progress.csv` shows 0.0% because the two break ties differently.
- **Likely cause:** the ratio rewards a tiny expected count. That comes from a small vehicle, and probably also from a part that is rare across the market. The next cell checks this.

## Day: 16 don’t trust small numbers

| example | expected | raw_ratio | ratio_shrunk | excess_score | growth_score | excess_and_growth | flagged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| popular pickup, brakes | 20.00 | 2.25 | 2.00 | 5.97 | 1.75 | 7.72 | True |
| small trailer, wheels | 0.06 | 50.00 | 1.58 | 4.46 | 0.30 | 4.76 | True |
