"""List every raw component name, most common first, ready to be grouped by hand."""
import duckdb

duckdb.sql("""
    COPY (
        SELECT component_raw, sum(n_complaints) AS n_complaints, sum(n_recalls) AS n_recalls,
               '' AS component
        FROM (
            SELECT split_part(component_raw, ':', 1) AS component_raw,
                   count(*) AS n_complaints, 0 AS n_recalls
            FROM 'data/clean/complaints.parquet' GROUP BY 1
            UNION ALL
            SELECT split_part(component_raw, ':', 1), 0, count(DISTINCT campaign)
            FROM 'data/clean/recalls.parquet' GROUP BY 1
        )
        GROUP BY 1 ORDER BY n_recalls DESC, n_complaints DESC
    ) TO 'data/component_map_todo.csv' (HEADER)
""")
