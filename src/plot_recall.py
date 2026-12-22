"""Chart complaints before any recall you choose. Change the six lines below, then run it."""
from pathlib import Path
import duckdb
import matplotlib.pyplot as plt
import pandas as pd

MAKE = "HONDA"                 # exactly as in the recalls table
MODEL = "MODEL 4"
YEARS = (2016, 2019)           # first and last model year
COMPONENT = "AIR BAGS"         # how the component name starts
RECALL_DATE = "2024-10-15"
FILE_NAME = "my_recall.png"

df = duckdb.execute("""
    SELECT date_trunc('month', known_on) AS month, count(DISTINCT odino) AS complaints
    FROM 'data/clean/complaints.parquet'
    WHERE make = ? AND model = ? AND model_year BETWEEN ? AND ?
      AND starts_with(component_raw, ?)
      AND known_on >= CAST(? AS DATE) - INTERVAL 4 YEAR
    GROUP BY 1 ORDER BY 1
""", [MAKE, MODEL, *YEARS, COMPONENT, RECALL_DATE]).df()

if df.empty:
    raise SystemExit("No complaints matched. Check the spelling against the recalls table.")

plt.figure(figsize=(9, 4))
plt.bar(df["month"], df["complaints"], width=25, color="#9db4c8")
plt.axvline(pd.Timestamp(RECALL_DATE), color="#b3261e", label="Recall filed")
plt.legend(loc="upper left")
plt.title(f"{COMPONENT.title()} complaints per month, {YEARS[0]}-{YEARS[1]} {MAKE.title()} {MODEL.title()}")
plt.ylabel("Complaints")
plt.tight_layout()
Path("reports").mkdir(exist_ok=True)
plt.savefig(f"reports/{FILE_NAME}", dpi=150)
print(f"Saved reports/{FILE_NAME} from {df['complaints'].sum()} complaints")
