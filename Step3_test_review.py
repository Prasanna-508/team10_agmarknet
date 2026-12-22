
import duckdb

con = duckdb.connect("harvestiq.duckdb")

# Find possible test/demo transactions
query = """
SELECT
    row_id,
    TXN_NO,
    TXN_DATE,
    TYPE,
    PARTY_CODE,
    PARTY_NAME,
    MOBILE,
    QTY,
    UNIT,
    RATE,
    AMOUNT,
    MARKET,
    REMARKS
FROM raw_transactions
WHERE LOWER(COALESCE(PARTY_NAME, '')) LIKE '%test%'
   OR LOWER(COALESCE(PARTY_NAME, '')) LIKE '%demo%'
   OR LOWER(COALESCE(REMARKS, '')) LIKE '%test%'
   OR LOWER(COALESCE(REMARKS, '')) LIKE '%demo%'
ORDER BY TXN_NO, row_id
"""

result = con.execute(query).fetchdf()

print("\n--- POSSIBLE TEST / DEMO ROWS ---")
print(result.to_string(index=False))

print("\nTotal possible test/demo rows:", len(result))

# Check exact duplicate source records
print("\n--- FULL SOURCE ROW DUPLICATE GROUPS ---")

duplicates = con.execute("""
    SELECT
        TXN_NO, TXN_DATE, TYPE, PARTY_CODE,
        PARTY_NAME, MOBILE, VILLAGE, VARIETY,
        GRADE, QTY, UNIT, RATE, AMOUNT,
        MARKET, PAY_DATE, REMARKS, CHAWL_NO,
        COUNT(*) AS occurrences
    FROM raw_transactions
    GROUP BY ALL
    HAVING COUNT(*) > 1
    ORDER BY occurrences DESC
""").fetchdf()

print(duplicates.to_string(index=False))

print("\nFull source duplicate groups:", len(duplicates))

con.close()
