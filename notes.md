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
“Half of complaints appear _on the same day they are received_, but the slowest 1% take [C] days or more.”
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
