import os
import pandas as pd
import oracledb
from dotenv import load_dotenv

load_dotenv()

df = pd.read_csv("data/cleaned/sales_cleaned.csv", dtype={"postal_code": str})

conn = oracledb.connect(
    user=os.getenv("ORACLE_USER"),
    password=os.getenv("ORACLE_PASSWORD"),
    dsn=os.getenv("ORACLE_DSN"),
)

with conn.cursor() as cur:
    # Clear fact table so re-running stays idempotent
    cur.execute("TRUNCATE TABLE fact_sales")

    # 1. Load dim_regions
    regions = [(r,) for r in df["region"].unique()]
    cur.executemany(
        "MERGE INTO dim_regions d USING (SELECT :1 AS region_name FROM dual) s "
        "ON (d.region_name = s.region_name) "
        "WHEN NOT MATCHED THEN INSERT (region_name) VALUES (s.region_name)",
        regions,
    )
    cur.execute("SELECT region_name, region_id FROM dim_regions")
    region_map = dict(cur.fetchall())

    # 2. Load dim_customers (deduplicated by customer_id)
    cust_df = df[["customer_id", "customer_name", "segment"]].drop_duplicates(subset=["customer_id"])
    cur.executemany(
        "MERGE INTO dim_customers d "
        "USING (SELECT :1 AS customer_id, :2 AS customer_name, :3 AS segment FROM dual) s "
        "ON (d.customer_id = s.customer_id) "
        "WHEN NOT MATCHED THEN INSERT (customer_id, customer_name, segment) "
        "VALUES (s.customer_id, s.customer_name, s.segment)",
        list(cust_df.itertuples(index=False, name=None)),
    )

    # 3. Load dim_products (deduplicated by product_id)
    prod_df = df[["product_id", "category", "sub_category", "product_name"]].drop_duplicates(subset=["product_id"])
    cur.executemany(
        "MERGE INTO dim_products d "
        "USING (SELECT :1 AS product_id, :2 AS category, :3 AS sub_category, :4 AS product_name FROM dual) s "
        "ON (d.product_id = s.product_id) "
        "WHEN NOT MATCHED THEN INSERT (product_id, category, sub_category, product_name) "
        "VALUES (s.product_id, s.category, s.sub_category, s.product_name)",
        list(prod_df.itertuples(index=False, name=None)),
    )

    # 4. Load fact_sales
    rows = [
        (
            str(r.order_id),
            str(r.order_date),
            None if pd.isna(r.ship_date) else str(r.ship_date),
            None if pd.isna(r.ship_mode) else str(r.ship_mode),
            str(r.customer_id),
            str(r.product_id),
            region_map[r.region],
            None if pd.isna(r.city) else str(r.city),
            None if pd.isna(r.state) else str(r.state),
            None if pd.isna(r.postal_code) else str(r.postal_code),
            float(r.sales),
        )
        for r in df.itertuples(index=False)
    ]
    cur.executemany(
        "INSERT INTO fact_sales "
        "(order_id, order_date, ship_date, ship_mode, customer_id, product_id, region_id, city, state, postal_code, sales_amount) "
        "VALUES (:1, TO_DATE(:2, 'YYYY-MM-DD'), TO_DATE(:3, 'YYYY-MM-DD'), :4, :5, :6, :7, :8, :9, :10, :11)",
        rows,
    )
    conn.commit()

print(f"Loaded {len(rows)} rows into Oracle.")
conn.close()