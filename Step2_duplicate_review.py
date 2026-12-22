
import duckdb

con = duckdb.connect("harvestiq.duckdb")

# 1. Count repeated transaction numbers
print("\n--- REPEATED TRANSACTION NUMBERS ---")

print(con.execute("""
    SELECT
        COUNT(*) AS rows_with_repeated_numbers
    FROM raw_transactions
    WHERE TXN_NO IN (
        SELECT TXN_NO
        FROM raw_transactions
        GROUP BY TXN_NO
        HAVING COUNT(*) > 1
    )
""").fetchdf())

# 2. Display all records having repeated transaction numbers
print("\n--- DETAILS OF REPEATED TRANSACTIONS ---")

duplicates = con.execute("""
    SELECT *
    FROM raw_transactions
    WHERE TXN_NO IN (
        SELECT TXN_NO
        FROM raw_transactions
        GROUP BY TXN_NO
        HAVING COUNT(*) > 1
    )
    ORDER BY TXN_NO, row_id
""").fetchdf()

print(duplicates.to_string(index=False))

# 3. Count exact duplicate transaction records
print("\n--- EXACT DUPLICATE RECORDS ---")

exact_duplicates = con.execute("""
    SELECT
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
        COUNT(*) AS occurrences
    FROM raw_transactions
    GROUP BY ALL
    HAVING COUNT(*) > 1
    ORDER BY occurrences DESC
""").fetchdf()

print(exact_duplicates.to_string(index=False))

print("\nExact duplicate groups:", len(exact_duplicates))

con.close()
