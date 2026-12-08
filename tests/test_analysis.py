from pathlib import Path

import pandas as pd

from src.analyze_car_sales import load_and_clean


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_load_and_clean_keeps_valid_rows():
    df, quality = load_and_clean(PROJECT_ROOT / "data" / "raw" / "car_sales_new.csv")

    assert len(df) > 0
    assert not df.duplicated().any()
    assert (df["price"] > 0).all()
    assert df["drive"].notna().all()
    assert df["engv"].notna().all()
    assert set(df["mileage_level"]).issubset({"low mileage", "high mileage"})
    assert quality["cleaned_rows"] == len(df)
