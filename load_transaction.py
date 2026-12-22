
import duckdb

# Connect to DuckDB database
con = duckdb.connect("harvestiq.duckdb")

# Load CSV into DuckDB table
con.execute("""
    CREATE OR REPLACE TABLE raw_transactions AS
    SELECT
        ROW_NUMBER() OVER () AS row_id,
        *,
        CAST('' AS VARCHAR) AS status
    FROM read_csv_auto(
        'C:\\Users\\kodal\\team10_agmarknet\\all_transaction_files.csv',
        header=True
    )
""")

# Check how many rows were saved
result = con.execute("""
    SELECT COUNT(*)
    FROM raw_transactions
""").fetchone()

print("Total transactions saved:", result[0])

# Display first 5 rows
print(con.execute("""
    SELECT * FROM raw_transactions LIMIT 5
""").fetchdf())

con.close()
