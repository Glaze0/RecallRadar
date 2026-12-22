"""Check data/component_map.csv before you use it."""
import pandas as pd

m = pd.read_csv("data/component_map.csv", encoding="utf-8-sig", keep_default_na=False)
m["component"] = m["component"].str.strip()
done = m["component"] != ""

print(f"Groups used: {m.loc[done, 'component'].nunique()}")
print(f"Complaint rows covered: {100 * m.loc[done, 'n_complaints'].sum() / m['n_complaints'].sum():.1f}%")
print(f"Recalls covered: {100 * m.loc[done, 'n_recalls'].sum() / m['n_recalls'].sum():.1f}%")

print("\nRows in each group:")
print(m[done].groupby("component")[["n_complaints", "n_recalls"]].sum()
      .sort_values("n_recalls", ascending=False).to_string())

todo = m[~done & (m["n_recalls"] >= 5)]
print("\nStill blank, with 5 or more recalls:")
print(todo[["component_raw", "n_complaints", "n_recalls"]].to_string(index=False) if len(todo) else "none")

groups = m[done].groupby("component")[["n_complaints", "n_recalls"]].sum()
one_sided = groups[(groups == 0).any(axis=1)]
print("\nGroups found in only one of the two files (these can never match):")
print(one_sided.to_string() if len(one_sided) else "none")
