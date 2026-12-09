from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/raw/retail_sales.csv")
CLEAN_PATH = Path("data/cleaned/sales_cleaned.csv")
REJECTED_PATH = Path("data/cleaned/sales_rejected.csv")


def read_csv_safely(path: Path) -> pd.DataFrame:
    """Read CSV trying UTF-8 first, falling back to latin1 if needed."""
    try:
        return pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="latin1")


def clean_sales_df(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Clean retail sales data and separate invalid rows for audit."""
    df = df.copy()
    df.columns = [
        c.strip().lower().replace(" ", "_").replace("-", "_")
        for c in df.columns
    ]

    # 1. Remove exact duplicate rows (ignoring row_id if present)
    dedup_cols = [c for c in df.columns if c != "row_id"]
    df = df.drop_duplicates(subset=dedup_cols)

    # 2. Parse DD/MM/YYYY dates safely (invalid dates become NaT)
    df["order_date"] = pd.to_datetime(
        df["order_date"], dayfirst=True, format="mixed", errors="coerce"
    )
    if "ship_date" in df.columns:
        df["ship_date"] = pd.to_datetime(
            df["ship_date"], dayfirst=True, format="mixed", errors="coerce"
        )

    # 3. Convert numeric columns safely
    df["sales"] = pd.to_numeric(df["sales"], errors="coerce")

    # 4. Identify invalid rows (null critical fields, bad dates, negative/zero sales)
    invalid_mask = (
        df["order_id"].isna()
        | df["order_date"].isna()
        | df["region"].isna()
        | df["category"].isna()
        | df["sales"].isna()
        | (df["sales"] <= 0)
    )

    rejected = df[invalid_mask].copy()
    cleaned = df[~invalid_mask].copy()

    # 5. Handle optional nulls & standardize text/date formatting
    if "postal_code" in cleaned.columns:
        cleaned["postal_code"] = (
            cleaned["postal_code"]
            .fillna("00000")
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
        )

    cleaned["region"] = cleaned["region"].astype(str).str.strip().str.title()
    cleaned["category"] = cleaned["category"].astype(str).str.strip().str.title()
    cleaned["order_date"] = cleaned["order_date"].dt.strftime("%Y-%m-%d")
    if "ship_date" in cleaned.columns:
        cleaned["ship_date"] = cleaned["ship_date"].dt.strftime("%Y-%m-%d")

    return cleaned, rejected


def main():
    raw_df = read_csv_safely(RAW_PATH)
    cleaned_df, rejected_df = clean_sales_df(raw_df)

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(CLEAN_PATH, index=False)
    rejected_df.to_csv(REJECTED_PATH, index=False)

    print(f"Raw rows      : {len(raw_df)}")
    print(f"Cleaned rows  : {len(cleaned_df)}")
    print(f"Rejected rows : {len(rejected_df)}")
    print(f"Cleaned Sales : {cleaned_df['sales'].sum():,.2f}")


if __name__ == "__main__":
    main()