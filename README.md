# RecallRadar

Ranks vehicle defect signals from public NHTSA complaints that look likely to be recalled in the next 180 days.

Work in progress. Complaints are unverified reports from owners. A signal is not proof of a defect.

## Run it

    pip install -r requirements.txt
    python src/download.py          # raw files into data/raw/<today>/
    python src/build_tables.py      # clean tables in data/clean/
    python -m pytest                # data checks
    python -m src.find_bad_rows     # which rows break a rule, if any
    python src/plot_case.py         # reports/gm_l87.png
    python src/list_components.py   # data/component_map_todo.csv, to fill in by hand
    python src/check_map.py         # checks data/component_map.csv
    python src/build_signals.py     # features, labels, base rate
    python src/show_examples.py     # SQL for checking three signals by hand

`sql/mysql/` holds the scripts for exploring the same data in MySQL Workbench 8.0.
