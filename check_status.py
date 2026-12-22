import duckdb

con = duckdb.connect("harvestiq.duckdb")

result = con.execute("""
    SELECT
        COUNT(*) AS total_rows,
        COUNT(*) FILTER (
            WHERE status IS NULL OR TRIM(status) = ''
        ) AS blank_status,
        COUNT(*) FILTER (
            WHERE status = 'loaded'
        ) AS loaded,
        COUNT(*) FILTER (
            WHERE status = 'loaded_with_correction'
        ) AS corrected,
        COUNT(*) FILTER (
            WHERE status = 'set_aside'
        ) AS set_aside
    FROM raw_transactions
""").fetchdf()

print(result)

con.close()