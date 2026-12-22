"""Chart complaints before the April 2025 recall of GM's 6.2L V8 engine (campaign 25V274)."""
from pathlib import Path
import duckdb
import matplotlib.pyplot as plt
import pandas as pd

df = duckdb.sql("""
    SELECT date_trunc('month', known_on) AS month, count(DISTINCT odino) AS complaints
    FROM 'data/clean/complaints.parquet'
    WHERE model_year BETWEEN 2021 AND 2024
      AND known_on >= DATE '2021-01-01'
      AND (model LIKE 'SILVERADO 1500%' OR model LIKE 'SIERRA 1500%' OR model LIKE 'TAHOE%'
           OR model LIKE 'SUBURBAN%' OR model LIKE 'YUKON%' OR model LIKE 'ESCALADE%')
      AND component_raw LIKE 'ENGINE%'
    GROUP BY 1 ORDER BY 1
""").df()

plt.figure(figsize=(9, 4))
plt.bar(df["month"], df["complaints"], width=25, color="#9db4c8")
plt.axvline(pd.Timestamp("2025-01-16"), color="#d9822b", linestyle="--", label="Investigation opened")
plt.axvline(pd.Timestamp("2025-04-24"), color="#b3261e", label="Recall filed")
plt.legend(loc="upper left")
plt.title("Engine complaints per month, 2021-2024 GM trucks and SUVs")
plt.ylabel("Complaints")
plt.tight_layout()
Path("reports").mkdir(exist_ok=True)
plt.savefig("reports/gm_l87.png", dpi=150)
print("Saved reports/gm_l87.png")
