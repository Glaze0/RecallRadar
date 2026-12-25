"""List recalled models whose name never appears in the complaints, with likely matches.

Writes data/model_map_todo.csv for you to check by hand in Excel.
"""
import difflib

import duckdb

con = duckdb.connect()
complaint_models = con.execute("""
    SELECT make, model, count(DISTINCT odino) AS complaints
    FROM 'data/clean/complaints.parquet' GROUP BY ALL""").df()
recall_models = con.execute("""
    SELECT make, model AS model_raw, count(DISTINCT campaign) AS campaigns
    FROM 'data/clean/recalls.parquet' GROUP BY ALL""").df()

known = set(zip(complaint_models["make"], complaint_models["model"]))
missing = recall_models[[(m, n) not in known for m, n in zip(recall_models["make"], recall_models["model_raw"])]]
missing = missing.sort_values("campaigns", ascending=False).reset_index(drop=True)

print(f"Recalled models: {len(recall_models):,}. Found in complaints: {len(recall_models) - len(missing):,} "
      f"({100 * (1 - len(missing) / len(recall_models)):.1f}%).")
print(f"Recall campaigns on models not found: {missing['campaigns'].sum():,} "
      f"of {recall_models['campaigns'].sum():,}.")

counts = dict(zip(zip(complaint_models["make"], complaint_models["model"]), complaint_models["complaints"]))
names_by_make = complaint_models.groupby("make")["model"].apply(list).to_dict()
for i in (1, 2, 3):
    missing[f"suggestion_{i}"] = ""
    missing[f"complaints_{i}"] = 0
for row in missing.itertuples():
    options = difflib.get_close_matches(row.model_raw, names_by_make.get(row.make, []), n=3, cutoff=0.6)
    for i, name in enumerate(options, 1):
        missing.loc[row.Index, f"suggestion_{i}"] = name
        missing.loc[row.Index, f"complaints_{i}"] = counts[(row.make, name)]
missing["model"] = ""

missing.to_csv("data/model_map_todo.csv", index=False, encoding="utf-8-sig")
print("\nSaved data/model_map_todo.csv. The 15 with the most recalls:")
print(missing.head(15)[["make", "model_raw", "campaigns", "suggestion_1", "complaints_1", "suggestion_2"]]
      .to_string(index=False))
