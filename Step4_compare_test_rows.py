import duckdb

con = duckdb.connect("harvestiq.duckdb")

query = """
SELECT
    a.row_id AS candidate_row_id,
    a.TXN_NO,
    a.PARTY_NAME AS candidate_name,
    a.QTY AS candidate_qty,
    a.PARTY_CODE AS candidate_party_code,

    b.row_id AS matching_row_id,
    b.PARTY_NAME AS matching_name,
    b.QTY AS matching_qty,
    b.PARTY_CODE AS matching_party_code,

    a.TXN_DATE,
    a.TYPE,
    a.UNIT,
    a.RATE,
    a.AMOUNT,
    a.MARKET,
    a.REMARKS

FROM raw_transactions a

JOIN raw_transactions b
    ON a.TXN_NO = b.TXN_NO
    AND a.row_id <> b.row_id

WHERE
    LOWER(TRIM(COALESCE(a.PARTY_NAME, ''))) IN
    ('demo', 'test', 'test entry')

ORDER BY a.TXN_NO, a.row_id
"""

result = con.execute(query).fetchdf()

print("\n--- TEST/DEMO ROW COMPARISON ---")
print(result.to_string(index=False))

print("\nTotal comparison records:", len(result))

con.close()