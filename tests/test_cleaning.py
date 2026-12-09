import pandas as pd
from src.clean_data import clean_sales_df


def test_cleaning_handles_nulls_duplicates_negatives_and_bad_dates():
    sample = pd.DataFrame([
        # Valid row (DD/MM/YYYY format)
        {"Row ID": 1, "Order ID": "ORD-1", "Order Date": "08/11/2017", "Region": "south ", "Category": "Furniture", "Postal Code": None, "Sales": 261.96},
        # Duplicate of ORD-1 (even with different Row ID)
        {"Row ID": 2, "Order ID": "ORD-1", "Order Date": "08/11/2017", "Region": "south ", "Category": "Furniture", "Postal Code": None, "Sales": 261.96},
        # Negative sales
        {"Row ID": 3, "Order ID": "ORD-2", "Order Date": "09/11/2017", "Region": "East", "Category": "Technology", "Postal Code": 10001, "Sales": -50.0},
        # Invalid date
        {"Row ID": 4, "Order ID": "ORD-3", "Order Date": "invalid-date", "Region": "North", "Category": "Office Supplies", "Postal Code": 10002, "Sales": 100.0},
        # Null region
        {"Row ID": 5, "Order ID": "ORD-4", "Order Date": "10/11/2017", "Region": None, "Category": "Office Supplies", "Postal Code": 10003, "Sales": 80.0},
    ])

    cleaned, rejected = clean_sales_df(sample)

    assert len(cleaned) == 1
    assert len(rejected) == 3
    assert cleaned.iloc[0]["region"] == "South"
    assert cleaned.iloc[0]["order_date"] == "2017-11-08"
    assert cleaned.iloc[0]["postal_code"] == "00000"
    assert cleaned.iloc[0]["sales"] == 261.96