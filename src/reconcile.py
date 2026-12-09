import os
import pandas as pd
import oracledb
from dotenv import load_dotenv

load_dotenv()

df = pd.read_csv("data/cleaned/sales_cleaned.csv")
csv_rows = len(df)
csv_sales = round(df["sales"].sum(), 2)

conn = oracledb.connect(
    user=os.getenv("ORACLE_USER"),
    password=os.getenv("ORACLE_PASSWORD"),
    dsn=os.getenv("ORACLE_DSN"),
)

with conn.cursor() as cur:
    cur.execute("SELECT COUNT(*), ROUND(SUM(sales_amount), 2) FROM fact_sales")
    ora_rows, ora_sales = cur.fetchone()

conn.close()

print(f"CSV    -> Rows: {csv_rows}, Sales: {csv_sales:,.2f}")
print(f"Oracle -> Rows: {ora_rows}, Sales: {ora_sales:,.2f}")
assert csv_rows == ora_rows, "Row count mismatch!"
assert abs(csv_sales - float(ora_sales)) < 0.01, "Total sales mismatch!"
print("RECONCILIATION PASSED!")