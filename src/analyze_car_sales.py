from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw" / "car_sales_new.csv"
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed" / "car_sales_clean.csv"
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"


def load_and_clean(path: Path) -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(path)

    df.columns = [column.strip().lower() for column in df.columns]
    df = df.replace("NA", pd.NA)

    text_columns = df.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()

    numeric_columns = ["price", "mileage", "engv", "year"]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    original_rows = len(df)
    df = df.drop_duplicates()
    duplicate_rows = original_rows - len(df)

    df["drive"] = df["drive"].fillna("UnSpecified")

    df["engv"] = df["engv"].fillna(
        df.groupby("car", observed=True)["engv"].transform("median")
    )
    df["engv"] = df["engv"].fillna(df["engv"].median())

    median_price = df.loc[df["price"] > 0, "price"].median()
    df["price"] = df["price"].mask(df["price"] <= 0, median_price)

    df["mileage"] = df["mileage"].clip(lower=0)
    median_mileage = df["mileage"].median()
    df["mileage_level"] = df["mileage"].map(
        lambda mileage: "high mileage" if mileage > median_mileage else "low mileage"
    )

    quality = {
        "source_rows": original_rows,
        "cleaned_rows": len(df),
        "duplicate_rows_removed": duplicate_rows,
        "missing_values_after_cleaning": {
            column: int(value)
            for column, value in df.isna().sum().items()
            if int(value) > 0
        },
        "median_mileage": float(median_mileage),
        "median_price": float(median_price),
        "median_engine_volume": float(df["engv"].median()),
    }
    return df, quality


def save_summary(df: pd.DataFrame, quality: dict) -> None:
    top_cars = df["car"].value_counts().head(10).rename_axis("car").reset_index(name="count")
    top_cars.to_csv(REPORT_DIR / "top_car_makes.csv", index=False)

    engine_summary = (
        df.groupby("engtype", observed=True)["price"]
        .agg(["count", "mean", "median"])
        .round(2)
        .reset_index()
    )
    engine_summary.to_csv(REPORT_DIR / "price_by_fuel_type.csv", index=False)

    numeric_summary = df.select_dtypes(include="number").describe().round(2)
    numeric_summary.to_csv(REPORT_DIR / "numeric_summary.csv")

    quality["top_car_make"] = top_cars.iloc[0]["car"]
    quality["top_car_count"] = int(top_cars.iloc[0]["count"])
    (REPORT_DIR / "data_quality.json").write_text(
        json.dumps(quality, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def create_charts(df: pd.DataFrame) -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams["figure.dpi"] = 120

    fig, ax = plt.subplots(figsize=(10, 6))
    df["car"].value_counts().head(10).sort_values().plot(kind="barh", ax=ax)
    ax.set_title("Top 10 Car Makes")
    ax.set_xlabel("Number of Listings")
    ax.set_ylabel("Car Make")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "top_car_makes.png")
    plt.close(fig)

    volkswagen = df.loc[df["car"].str.casefold() == "volkswagen"]
    if not volkswagen.empty:
        top_models = volkswagen["model"].value_counts().head(10).sort_values()
        fig, ax = plt.subplots(figsize=(10, 6))
        top_models.plot(kind="barh", ax=ax)
        ax.set_title("Top Volkswagen Models")
        ax.set_xlabel("Number of Listings")
        ax.set_ylabel("Model")
        fig.tight_layout()
        fig.savefig(CHART_DIR / "volkswagen_top_models.png")
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 6))
    fuel_counts = df["engtype"].value_counts()
    ax.pie(
        fuel_counts,
        labels=fuel_counts.index,
        autopct="%1.1f%%",
        startangle=140,
    )
    ax.set_title("Engine Fuel Type Distribution")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "fuel_type_distribution.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=df, x="mileage", y="price", alpha=0.35, ax=ax)
    ax.set_title("Mileage vs. Price")
    ax.set_xlabel("Mileage (thousand units)")
    ax.set_ylabel("Price")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "mileage_vs_price.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(data=df, x="year", y="price", alpha=0.35, ax=ax)
    ax.set_title("Year vs. Price")
    ax.set_xlabel("Year")
    ax.set_ylabel("Price")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "year_vs_price.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 7))
    sns.barplot(
        data=df,
        x="engtype",
        y="price",
        hue="drive",
        estimator="mean",
        errorbar=None,
        ax=ax,
    )
    ax.set_title("Average Price by Fuel Type and Drive")
    ax.set_xlabel("Fuel Type")
    ax.set_ylabel("Average Price")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "price_by_fuel_and_drive.png")
    plt.close(fig)

    numeric = df.select_dtypes(include="number")
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(numeric.corr(method="pearson"), annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set_title("Numeric Feature Correlation")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "correlation_heatmap.png")
    plt.close(fig)


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    df, quality = load_and_clean(RAW_DATA)
    PROCESSED_DATA.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_DATA, index=False)
    save_summary(df, quality)
    create_charts(df)

    print(json.dumps(quality, indent=2, ensure_ascii=False))
    print(f"Cleaned data: {PROCESSED_DATA}")
    print(f"Charts: {CHART_DIR}")


if __name__ == "__main__":
    main()
