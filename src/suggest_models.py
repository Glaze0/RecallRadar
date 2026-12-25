"""List recalled models whose name never appears in the complaints, with likely matches.

Writes data/model_map_todo.csv for you to check by hand in Excel. It lists only
names whose make does appear in the complaints, because those are the only
ones that a spelling fix can help.
"""
import difflib

import duckdb

con = duckdb.connect()
complaint_models = con.execute("""
    SELECT make, model, count(DISTINCT odino) AS complaints
    FROM 'data/clean/complaints.parquet' GROUP BY ALL""").df()
recall_models = con.execute("""
    SELECT make, model AS model_raw, count(DISTINCT campaign) AS campaigns, count(*) AS recall_rows
    FROM 'data/clean/recalls.parquet' GROUP BY ALL""").df()

known = set(zip(complaint_models["make"], complaint_models["model"]))
recall_models["found"] = [(m, n) in known for m, n in zip(recall_models["make"], recall_models["model_raw"])]
recall_models["make_has_complaints"] = recall_models["make"].isin(set(complaint_models["make"]))

found = recall_models[recall_models["found"]]
no_make = recall_models[~recall_models["found"] & ~recall_models["make_has_complaints"]]
to_check = recall_models[~recall_models["found"] & recall_models["make_has_complaints"]]

total = len(recall_models)
print(f"Recalled make-and-model names: {total:,}")
print(f"  Found in complaints:                       {len(found):>7,}  ({100 * len(found) / total:.1f}%)")
print(f"  Not found, make has no complaints at all:  {len(no_make):>7,}  (no spelling fix can help)")
print(f"  Not found, make does have complaints:      {len(to_check):>7,}  (check these in Excel)")
rows = recall_models["recall_rows"].sum()
print(f"\nShare of recall rows on a name found in complaints: "
      f"{100 * found['recall_rows'].sum() / rows:.1f}%")
print(f"Share on a make with no complaints at all:          "
      f"{100 * no_make['recall_rows'].sum() / rows:.1f}%")
print(f"Share left to check:                                "
      f"{100 * to_check['recall_rows'].sum() / rows:.1f}%")

top_no_make = (no_make.groupby("make")["campaigns"].sum()
               .sort_values(ascending=False).head(10))
print("\nMakes with recalls but no complaints at all, most campaigns first:")
print(top_no_make.to_string() if len(top_no_make) else "none")

counts = dict(zip(zip(complaint_models["make"], complaint_models["model"]), complaint_models["complaints"]))
names_by_make = complaint_models.groupby("make")["model"].apply(list).to_dict()
todo = (to_check.sort_values("campaigns", ascending=False)
        [["make", "model_raw", "campaigns"]].reset_index(drop=True))
for i in (1, 2, 3):
    todo[f"suggestion_{i}"] = ""
    todo[f"complaints_{i}"] = 0
for row in todo.itertuples():
    options = difflib.get_close_matches(row.model_raw, names_by_make[row.make], n=3, cutoff=0.6)
    for i, name in enumerate(options, 1):
        todo.loc[row.Index, f"suggestion_{i}"] = name
        todo.loc[row.Index, f"complaints_{i}"] = counts[(row.make, name)]
todo["model"] = ""

todo.to_csv("data/model_map_todo.csv", index=False, encoding="utf-8-sig")
print(f"\nSaved {len(todo):,} names to check in data/model_map_todo.csv. The 15 with the most recalls:")
print(todo.head(15)[["make", "model_raw", "campaigns", "suggestion_1", "complaints_1", "suggestion_2"]]
      .to_string(index=False))
