
import duckdb

con = duckdb.connect("harvestiq.duckdb")

# 1. Check total rows
print("\n1. TOTAL TRANSACTION ROWS")
print(con.execute("""
    SELECT COUNT(*) FROM raw_transactions
""").fetchone())

# 2. Inspect all columns
print("\n2. TABLE STRUCTURE")
print(con.execute("""
    DESCRIBE raw_transactions
""").fetchdf().to_string(index=False))

# 3. Find all transaction types
print("\n3. TRANSACTION TYPES")
print(con.execute("""
    SELECT
        TYPE,
        COUNT(*) AS total
    FROM raw_transactions
    GROUP BY TYPE
    ORDER BY total DESC
""").fetchdf().to_string(index=False))

# 4. Check missing values in every column
print("\n4. MISSING VALUES")
columns = con.execute("""
    DESCRIBE raw_transactions
""").fetchdf()["column_name"].tolist()

for column in columns:
    if column in ["row_id", "status"]:
        continue

    count = con.execute(f"""
        SELECT COUNT(*)
        FROM raw_transactions
        WHERE "{column}" IS NULL
           OR TRIM(CAST("{column}" AS VARCHAR)) = ''
    """).fetchone()[0]

    print(f"{column}: {count} missing")

# 5. Check duplicate transaction numbers
print("\n5. DUPLICATE TRANSACTION NUMBERS")
print(con.execute("""
    SELECT TXN_NO, COUNT(*) AS total
    FROM raw_transactions
    WHERE TXN_NO IS NOT NULL
    GROUP BY TXN_NO
    HAVING COUNT(*) > 1
    ORDER BY total DESC
""").fetchdf().to_string(index=False))

con.close()

