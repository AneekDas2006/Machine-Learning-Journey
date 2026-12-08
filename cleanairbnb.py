import sys
import numpy as np
import pandas as pd

SERVICE_FEE_RATE = 0.20  


def to_money(s: pd.Series) -> pd.Series:
    """'$1,060 ' -> 1060.0"""
    return pd.to_numeric(s.astype("string").str.replace(r"[$,\s]", "", regex=True), errors="coerce")


def clean(df: pd.DataFrame) -> pd.DataFrame:
    log = {"rows_in": len(df)}

    df = df.rename(columns=lambda c: c.strip().lower().replace(" ", "_"))

    df = df.drop_duplicates()
    log["duplicates_removed"] = log["rows_in"] - len(df)

    df = df.drop(columns=[c for c in ["license"] if c in df.columns])

    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].astype("string").str.strip().replace("", pd.NA)


    df["price"] = to_money(df["price"])
    df["service_fee"] = to_money(df["service_fee"])

    m = df["price"].isna() & df["service_fee"].notna()
    df.loc[m, "price"] = (df.loc[m, "service_fee"] / SERVICE_FEE_RATE).round()
    m = df["service_fee"].isna() & df["price"].notna()
    df.loc[m, "service_fee"] = (df.loc[m, "price"] * SERVICE_FEE_RATE).round()

    df["neighbourhood_group"] = (
        df["neighbourhood_group"].str.title()
        .replace({"Brookln": "Brooklyn", "Manhatan": "Manhattan"})
    )
    df["neighbourhood"] = df["neighbourhood"].str.replace(r",\s*Staten Island$", "", regex=True)
    df["room_type"] = df["room_type"].str.strip()
    df["cancellation_policy"] = df["cancellation_policy"].str.lower()
    df["host_identity_verified"] = df["host_identity_verified"].str.lower()

    df["country"] = "United States"
    df["country_code"] = "US"

    df["instant_bookable"] = (
        df["instant_bookable"].astype("string").str.lower().map({"true": True, "false": False})
    ).astype("boolean")

    df["last_review"] = pd.to_datetime(df["last_review"], format="%m/%d/%Y", errors="coerce")

    df.loc[df["minimum_nights"] < 1, "minimum_nights"] = np.nan          
    df.loc[df["minimum_nights"] > 365, "minimum_nights"] = np.nan        
    df.loc[~df["availability_365"].between(0, 365), "availability_365"] = np.nan
    df.loc[~df["review_rate_number"].between(1, 5), "review_rate_number"] = np.nan

    df.loc[df["number_of_reviews"].eq(0) & df["reviews_per_month"].isna(), "reviews_per_month"] = 0.0

    before = len(df)
    df = df.dropna(subset=["lat", "long"])
    log["dropped_no_coordinates"] = before - len(df)

    for c in ["name", "host_name", "host_identity_verified", "neighbourhood_group",
              "neighbourhood", "cancellation_policy"]:
        df[c] = df[c].fillna("Unknown")

    for c in ["construction_year", "minimum_nights", "number_of_reviews", "review_rate_number",
              "calculated_host_listings_count", "availability_365"]:
        df[c] = df[c].round().astype("Int64")
    df["host_id"] = df["host_id"].astype("int64")

    q1, q3 = df["price"].quantile([0.25, 0.75])
    df["price_outlier"] = (df["price"] > q3 + 3 * (q3 - q1)) | (df["price"] < 0)

    log["rows_out"] = len(df)
    df.attrs["log"] = log
    return df.reset_index(drop=True)


def main(src: str, dst: str) -> None:
    raw = pd.read_csv(src, low_memory=False)
    out = clean(raw)
    out.to_csv(dst, index=False)

    print("Cleaning summary:", out.attrs["log"])
    print("\nRemaining missing values:")
    na = out.isna().sum()
    print(na[na > 0].to_string())
    print(f"\nSaved -> {dst}  {out.shape}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python clean_airbnb.py <input.csv> <output.csv>")
    main(sys.argv[1], sys.argv[2])