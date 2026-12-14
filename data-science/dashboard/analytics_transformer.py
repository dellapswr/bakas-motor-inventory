
"""
Bakas Motor - Business Analytics Dashboard
Analytics Transformation Layer

Responsibilities:
- Validate raw database DataFrames.
- Transform inventory and transaction data.
- Calculate inventory movement indicators.
- Generate rule-based restock recommendations.
- Prepare analytics DataFrames for the dashboard.

This module does not modify the database.
"""

import numpy as np
import pandas as pd

# ============================================================
# CONFIGURATION
# ============================================================

PLANNING_HORIZON_DAYS = 7

# ============================================================
# CUSTOM EXCEPTION
# ============================================================

class AnalyticsTransformationError(ValueError):
    """Raised when analytics data validation fails."""

# ============================================================
# DATA VALIDATION HELPERS
# ============================================================

def require_columns(df, columns, name):
    """Validate required columns and return a copy."""

    missing = set(columns) - set(df.columns)

    if missing:
        raise AnalyticsTransformationError(
            f"{name}: missing columns {sorted(missing)}"
        )

    return df.loc[:, columns].copy()


def numeric_column(
    df,
    column,
    *,
    integer=False,
    minimum=0,
):
    """Validate and convert numeric columns."""

    values = pd.to_numeric(
        df[column],
        errors="coerce",
    )

    if (
        values.isna().any()
        or not np.isfinite(values).all()
        or (values < minimum).any()
    ):
        raise AnalyticsTransformationError(
            f"Invalid numeric values: {column}"
        )

    if integer and (values % 1 != 0).any():
        raise AnalyticsTransformationError(
            f"Non-integer values: {column}"
        )

    df[column] = values.astype(
        "int64" if integer else "float64"
    )


def validate_id(df, column):
    """Validate positive and unique identifiers."""

    numeric_column(
        df,
        column,
        integer=True,
        minimum=1,
    )

    if df[column].duplicated().any():
        raise AnalyticsTransformationError(
            f"Duplicate IDs: {column}"
        )


# ============================================================
# MAIN ANALYTICS TRANSFORMATION
# ============================================================

def build_analytics(
    snapshot: dict[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:

    """
    Transform a PostgreSQL snapshot into inventory analytics
    and rule-based restock recommendations.

    The original snapshot is not modified.
    """

    # --------------------------------------------------------
    # 1. Validate required columns
    # --------------------------------------------------------

    c = require_columns(
        snapshot["categories"],
        [
            "id",
            "name",
        ],
        "categories",
    )

    i = require_columns(
        snapshot["items"],
        [
            "id",
            "name",
            "category_id",
            "unit",
            "stock",
            "min_stock",
            "cost_price",
            "selling_price",
        ],
        "items",
    )

    t = require_columns(
        snapshot["transactions"],
        [
            "id",
            "item_id",
            "type",
            "quantity",
            "transaction_date",
        ],
        "transactions",
    )

    # --------------------------------------------------------
    # 2. Validate identifiers and text values
    # --------------------------------------------------------

    for df in (c, i, t):
        validate_id(df, "id")

    for df, col in (
        (c, "name"),
        (i, "name"),
        (i, "unit"),
    ):
        if (
            df[col].isna().any()
            or df[col].astype(str).str.strip().eq("").any()
        ):
            raise AnalyticsTransformationError(
                f"Missing text values: {col}"
            )

    # --------------------------------------------------------
    # 3. Validate inventory and transaction values
    # --------------------------------------------------------

    for col in ("stock", "min_stock"):
        numeric_column(
            i,
            col,
            integer=True,
        )

    for col in ("cost_price", "selling_price"):
        numeric_column(i, col)

    numeric_column(
        t,
        "item_id",
        integer=True,
        minimum=1,
    )

    numeric_column(
        t,
        "quantity",
        integer=True,
        minimum=1,
    )

    if not t["type"].isin(["IN", "OUT"]).all():
        raise AnalyticsTransformationError(
            "Invalid transaction type."
        )

    if not t["item_id"].isin(i["id"]).all():
        raise AnalyticsTransformationError(
            "Unknown transaction item ID."
        )

    if not i["category_id"].dropna().isin(c["id"]).all():
        raise AnalyticsTransformationError(
            "Unknown category ID."
        )

    # --------------------------------------------------------
    # 4. Determine historical observation period
    # --------------------------------------------------------

    t["transaction_date"] = pd.to_datetime(
        t["transaction_date"],
        errors="coerce",
    ).dt.normalize()

    if t["transaction_date"].isna().any():
        raise AnalyticsTransformationError(
            "Invalid transaction date."
        )

    history_days = (
        0
        if t.empty
        else (
            t["transaction_date"].max()
            - t["transaction_date"].min()
        ).days + 1
    )

    # --------------------------------------------------------
    # 5. Prepare inventory master data
    # --------------------------------------------------------

    inventory = i.rename(
        columns={
            "id": "item_id",
            "name": "item_name",
            "stock": "current_stock",
            "min_stock": "min_stock_threshold",
        }
    )

    inventory["category"] = (
        inventory["category_id"]
        .map(c.set_index("id")["name"])
        .fillna("Tanpa Kategori")
    )

    inventory = inventory.drop(
        columns="category_id"
    )

    # --------------------------------------------------------
    # 6. Aggregate inventory transactions
    # --------------------------------------------------------

    for direction in ("IN", "OUT"):

        suffix = direction.lower()

        grouped = (
            t.loc[t["type"].eq(direction)]
            .groupby("item_id")["quantity"]
        )

        inventory[f"total_qty_{suffix}"] = (
            inventory["item_id"]
            .map(grouped.sum())
            .fillna(0)
            .astype("int64")
        )

        inventory[f"tx_{suffix}_count"] = (
            inventory["item_id"]
            .map(grouped.size())
            .fillna(0)
            .astype("int64")
        )

    # --------------------------------------------------------
    # 7. Calculate movement classification
    # --------------------------------------------------------

    out = inventory["total_qty_out"]
    stock = inventory["current_stock"]
    minimum = inventory["min_stock_threshold"]

    needs_restock = stock.le(minimum)

    inventory["movement_category"] = np.where(
        out.gt(0) & out.ge(out.median()),
        "Fast-Moving",
        "Slow-Moving",
    )

    # --------------------------------------------------------
    # 8. Calculate daily inventory consumption
    # --------------------------------------------------------

    inventory["history_start"] = (
        t["transaction_date"].min()
    )

    inventory["history_end"] = (
        t["transaction_date"].max()
    )

    inventory["history_days"] = history_days

    inventory["avg_daily_out"] = (
        out / history_days
        if history_days
        else np.nan
    )

    inventory["estimated_days_left"] = (
        stock
        / inventory["avg_daily_out"].where(
            inventory["avg_daily_out"].gt(0)
        )
    )

    # --------------------------------------------------------
    # 9. Calculate inventory stock status
    # --------------------------------------------------------

    inventory["restock_status"] = np.where(
        needs_restock,
        "Perlu Restock",
        "Aman",
    )

    inventory["stock_gap"] = (
        minimum - stock
    ).clip(lower=0)

    # --------------------------------------------------------
    # 10. Calculate rule-based replenishment
    # --------------------------------------------------------

    # Integer ceiling division avoids rounding errors
    # when estimating whole units of demand.

    demand = (
        (
            out * PLANNING_HORIZON_DAYS
            + history_days - 1
        ) // history_days
        if history_days
        else pd.Series(
            0,
            index=inventory.index,
            dtype="int64",
        )
    )

    inventory["estimated_demand_7d"] = (
        demand if history_days else np.nan
    )

    inventory["target_stock"] = minimum + demand

    inventory["suggested_restock_qty"] = (
        (
            inventory["target_stock"] - stock
        )
        .clip(lower=0)
        .where(needs_restock, 0)
        .astype("int64")
    )

    # Use string identifiers for dashboard display.

    inventory["item_id"] = (
        inventory["item_id"].astype(str)
    )

    # --------------------------------------------------------
    # 11. Build restock recommendation DataFrame
    # --------------------------------------------------------

    restock = inventory.copy()

    restock["recommended_order_qty"] = (
        restock["suggested_restock_qty"]
    )

    restock["estimated_restock_cost"] = (
        restock["recommended_order_qty"]
        * restock["cost_price"]
    ).round(2)

    # --------------------------------------------------------
    # 12. Determine restock urgency
    # --------------------------------------------------------

    restock["urgency_rank"] = np.select(
        [
            stock.eq(0),
            stock.lt(minimum),
            stock.eq(minimum),
        ],
        [
            1,
            2,
            3,
        ],
        default=4,
    )

    restock["urgency_level"] = (
        restock["urgency_rank"].map(
            {
                1: "Kritis - Perlu Evaluasi Segera",
                2: "Prioritas Tinggi - Perlu Restock",
                3: "Perlu Restock - Batas Minimum",
                4: "Normal (Belum Perlu)",
            }
        )
    )

    # --------------------------------------------------------
    # 13. Generate recommendation explanations
    # --------------------------------------------------------

    restock["recommendation_note"] = np.select(
        [
            ~needs_restock,
            stock.eq(0) & restock["recommended_order_qty"].eq(0),
            stock.eq(0),
            restock["recommended_order_qty"].eq(0),
            out.eq(0),
            stock.lt(minimum),
        ],
        [
            (
                "Stok di atas batas minimum; "
                "pantau berkala."
            ),
            (
                "Stok habis, tetapi jumlah beli hasil aturan nol; "
                "evaluasi manual segera."
            ),
            (
                "Stok habis; evaluasi segera "
                "dan prioritaskan pembelian."
            ),
            (
                "Stok tepat pada batas minimum tanpa "
                "estimasi kebutuhan positif; evaluasi manual."
            ),
            (
                "Stok di bawah batas minimum tanpa histori OUT; "
                "rekomendasi hanya menutup kekurangan minimum stok."
            ),
            (
                "Stok di bawah batas minimum; "
                "pertimbangkan kebutuhan 7 hari "
                "berdasarkan histori OUT."
            ),
        ],
        default=(
            "Stok tepat pada batas minimum; "
            "pertimbangkan kebutuhan 7 hari berdasarkan histori OUT."
        ),
    )

    # --------------------------------------------------------
    # 14. Sort restock recommendations
    # --------------------------------------------------------

    restock = restock.sort_values(
        by=[
            "urgency_rank",
            "estimated_days_left",
            "stock_gap",
            "item_id",
        ],
        ascending=[True, True, False, True],
        na_position="last",
        key=lambda col: pd.to_numeric(col) if col.name == "item_id" else col,
    ).reset_index(drop=True)

    # --------------------------------------------------------
    # 15. Return analytics DataFrames
    # --------------------------------------------------------

    return {
        "inventory_analytics": (
            inventory.reset_index(drop=True)
        ),
        "restock_recommendations": restock,
    }
