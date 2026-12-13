
"""
Bakas Motor - Business Analytics Dashboard
Analytics Validation Script

Validates:
- DataFrame integrity
- Per-item source consistency
- Rule-based replenishment calculations
- Financial consistency
- CSV baseline compatibility
- Inventory edge cases
"""

import sys
import math

from pathlib import Path
from decimal import Decimal
from fractions import Fraction
from statistics import median

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

from dashboard.database_loader import load_database_snapshot
from dashboard.analytics_transformer import (
    build_analytics,
    AnalyticsTransformationError,
)


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def close(a, b):
    return math.isclose(
        float(a),
        float(b),
        rel_tol=1e-9,
        abs_tol=1e-9,
    )


# PostgreSQL prices use two decimal places. Convert through text to
# avoid binary floating-point artifacts in financial comparisons.
def money(value):
    return Decimal(str(value))


def expected_note(stock, minimum, qty_out, order_qty):
    """Expected explanation for each business condition."""
    if stock > minimum:
        return "Stok di atas batas minimum; pantau berkala."
    if stock == 0:
        if order_qty == 0:
            return (
                "Stok habis, tetapi jumlah beli hasil aturan nol; "
                "evaluasi manual segera."
            )
        return "Stok habis; evaluasi segera dan prioritaskan pembelian."
    if order_qty == 0:
        return (
            "Stok tepat pada batas minimum tanpa "
            "estimasi kebutuhan positif; evaluasi manual."
        )
    if qty_out == 0:
        return (
            "Stok di bawah batas minimum tanpa histori OUT; "
            "rekomendasi hanya menutup kekurangan minimum stok."
        )
    if stock < minimum:
        return (
            "Stok di bawah batas minimum; "
            "pertimbangkan kebutuhan 7 hari berdasarkan histori OUT."
        )
    return (
        "Stok tepat pada batas minimum; "
        "pertimbangkan kebutuhan 7 hari berdasarkan histori OUT."
    )


def validate_snapshot(snapshot, *, verbose=True):

    def report(*args):
        if verbose:
            print(*args)

    result = build_analytics(snapshot)

    check(
        set(result) == {"inventory_analytics", "restock_recommendations"},
        "Unexpected analytics result keys",
    )

    inventory = result["inventory_analytics"]
    restock = result["restock_recommendations"]

    items = snapshot["items"]
    transactions = snapshot["transactions"]
    categories = snapshot["categories"]

    report("\nA. DATAFRAME INTEGRITY")

    expected_ids = set(items["id"].astype(str))

    inventory_columns = {
        "item_id", "item_name", "category", "unit", "current_stock",
        "min_stock_threshold", "cost_price", "selling_price",
        "total_qty_in", "total_qty_out", "tx_in_count", "tx_out_count",
        "movement_category", "history_start", "history_end", "history_days",
        "avg_daily_out", "estimated_days_left", "restock_status", "stock_gap",
        "estimated_demand_7d", "target_stock", "suggested_restock_qty",
    }
    restock_columns = inventory_columns | {
        "recommended_order_qty", "estimated_restock_cost", "urgency_rank",
        "urgency_level", "recommendation_note",
    }

    for name, df in result.items():
        required = inventory_columns if name == "inventory_analytics" else restock_columns
        check(
            df.columns.is_unique and required.issubset(df.columns),
            f"{name}: missing or duplicate columns",
        )

        check(
            len(df) == len(items),
            f"{name}: row count mismatch",
        )

        check(
            df["item_id"].is_unique,
            f"{name}: duplicate item IDs",
        )

        check(
            set(df["item_id"]) == expected_ids,
            f"{name}: item ID mismatch",
        )

        report(f"[PASS] {name}: {df.shape}")

    i = inventory.set_index("item_id")
    r = restock.set_index("item_id")

    category_map = categories.set_index("id")["name"]

    tx_dates = pd.to_datetime(
        transactions["transaction_date"]
    ).dt.normalize()

    history_days = (
        (tx_dates.max() - tx_dates.min()).days + 1
        if not transactions.empty
        else 0
    )

    out_totals = [
        int(
            transactions.loc[
                transactions["item_id"].eq(item_id)
                & transactions["type"].eq("OUT"),
                "quantity",
            ].sum()
        )
        for item_id in items["id"]
    ]

    movement_median = (
        median(out_totals) if out_totals else 0
    )

    report("\nB. PER-ITEM BUSINESS LOGIC")

    validated = 0
    expected_sort_keys = {}
    expected_purchase_cost = Decimal("0.00")
    urgency_labels = {
        1: "Kritis - Perlu Evaluasi Segera",
        2: "Prioritas Tinggi - Perlu Restock",
        3: "Perlu Restock - Batas Minimum",
        4: "Normal (Belum Perlu)",
    }

    for item in items.itertuples(index=False):

        item_id = str(item.id)

        a = i.loc[item_id]
        b = r.loc[item_id]

        tx = transactions[
            transactions["item_id"].eq(item.id)
        ]

        tx_in = tx[tx["type"].eq("IN")]
        tx_out = tx[tx["type"].eq("OUT")]

        qty_in = int(tx_in["quantity"].sum())
        qty_out = int(tx_out["quantity"].sum())

        stock = int(item.stock)
        minimum = int(item.min_stock)

        expected_category = (
            "Tanpa Kategori"
            if pd.isna(item.category_id)
            else category_map.loc[item.category_id]
        )

        expected_status = (
            "Perlu Restock"
            if stock <= minimum
            else "Aman"
        )

        expected_movement = (
            "Fast-Moving"
            if qty_out > 0 and qty_out >= movement_median
            else "Slow-Moving"
        )

        demand = (
            math.ceil(Fraction(qty_out * 7, history_days))
            if history_days
            else 0
        )

        target = minimum + demand

        expected_qty = (
            max(0, target - stock)
            if stock <= minimum
            else 0
        )

        expected_cost = expected_qty * money(item.cost_price)
        expected_purchase_cost += expected_cost

        expected_rank = (
            1 if stock == 0
            else 2 if stock < minimum
            else 3 if stock == minimum
            else 4
        )

        expected_values = {
            "item_name": item.name,
            "category": expected_category,
            "unit": item.unit,
            "current_stock": stock,
            "min_stock_threshold": minimum,
            "total_qty_in": qty_in,
            "total_qty_out": qty_out,
            "tx_in_count": len(tx_in),
            "tx_out_count": len(tx_out),
            "movement_category": expected_movement,
            "restock_status": expected_status,
            "history_days": history_days,
            "stock_gap": max(0, minimum - stock),
            "target_stock": target,
            "suggested_restock_qty": expected_qty,
        }

        for column, expected in expected_values.items():

            check(
                a[column] == expected,
                f"Item {item_id}: {column} mismatch",
            )

            check(
                b[column] == expected,
                f"Restock {item_id}: {column} mismatch",
            )

        # Check all remaining shared fields against source calculations.
        for frame_name, row in (("Inventory", a), ("Restock", b)):
            prefix = f"{frame_name} {item_id}"

            for column in ("cost_price", "selling_price"):
                check(
                    money(row[column]) == money(getattr(item, column)),
                    f"{prefix}: {column} mismatch",
                )

            for column, expected_date in (
                ("history_start", tx_dates.min()),
                ("history_end", tx_dates.max()),
            ):
                date_ok = (
                    pd.isna(row[column])
                    if pd.isna(expected_date)
                    else row[column] == expected_date
                )
                check(date_ok, f"{prefix}: {column} mismatch")

            if history_days:
                check(
                    close(row["avg_daily_out"], qty_out / history_days),
                    f"{prefix}: average daily outflow mismatch",
                )
                check(
                    row["estimated_demand_7d"] == demand,
                    f"{prefix}: estimated demand mismatch",
                )
            else:
                check(
                    pd.isna(row["avg_daily_out"])
                    and pd.isna(row["estimated_demand_7d"]),
                    f"{prefix}: missing history handling failed",
                )

            if qty_out > 0 and history_days:
                check(
                    close(row["estimated_days_left"], stock * history_days / qty_out),
                    f"{prefix}: estimated days left mismatch",
                )
            else:
                check(
                    pd.isna(row["estimated_days_left"]),
                    f"{prefix}: zero outflow handling failed",
                )

        check(
            b["recommended_order_qty"] == expected_qty,
            f"Restock {item_id}: recommended quantity mismatch",
        )
        check(
            money(b["estimated_restock_cost"]) == expected_cost,
            f"Restock {item_id}: estimated restock cost mismatch",
        )
        check(
            b["urgency_rank"] == expected_rank,
            f"Restock {item_id}: urgency rank mismatch",
        )
        check(
            b["urgency_level"] == urgency_labels[expected_rank],
            f"Restock {item_id}: urgency level mismatch",
        )
        check(
            b["recommendation_note"] == expected_note(stock, minimum, qty_out, expected_qty),
            f"Restock {item_id}: recommendation note mismatch",
        )

        # Use validated days-left values to avoid differences in the
        # floating-point evaluation order of equivalent formulas.
        days = b["estimated_days_left"]
        expected_sort_keys[item_id] = (
            expected_rank,
            float("inf") if pd.isna(days) else float(days),
            -max(0, minimum - stock),
            int(item.id),
        )

        validated += 1

    report(
        f"[PASS] Per-item validation: "
        f"{validated}/{len(items)}"
    )

    report("[PASS] Shared values in both DataFrames")
    report("[PASS] Urgency levels and recommendation notes")

    expected_order = sorted(expected_sort_keys, key=expected_sort_keys.__getitem__)
    check(
        restock["item_id"].tolist() == expected_order,
        "Restock priority order mismatch",
    )
    report("[PASS] Restock priority order")

    report("\nC. FINANCIAL CONSISTENCY")

    source_cost = sum(
        (int(row.stock) * money(row.cost_price) for row in items.itertuples(index=False)),
        Decimal("0.00"),
    )
    source_retail = sum(
        (int(row.stock) * money(row.selling_price) for row in items.itertuples(index=False)),
        Decimal("0.00"),
    )
    source_profit = sum(
        (int(row.stock) * (money(row.selling_price) - money(row.cost_price))
         for row in items.itertuples(index=False)),
        Decimal("0.00"),
    )
    analytics_cost = sum(
        (int(row.current_stock) * money(row.cost_price)
         for row in inventory.itertuples(index=False)),
        Decimal("0.00"),
    )
    analytics_retail = sum(
        (int(row.current_stock) * money(row.selling_price)
         for row in inventory.itertuples(index=False)),
        Decimal("0.00"),
    )
    analytics_purchase_cost = sum(
        (money(value) for value in restock["estimated_restock_cost"]),
        Decimal("0.00"),
    )

    check(source_cost == analytics_cost, "Inventory cost value mismatch")
    check(source_retail == analytics_retail, "Potential retail value mismatch")
    check(source_profit == analytics_retail - analytics_cost, "Potential gross profit mismatch")
    check(expected_purchase_cost == analytics_purchase_cost, "Total restock cost mismatch")

    report("[PASS] Inventory cost value")
    report("[PASS] Potential retail value")
    report("[PASS] Potential gross profit")
    report("[PASS] Total estimated restock cost")

    return result


def compare_csv_baseline(inventory):

    print("\nD. CSV BASELINE COMPARISON")

    path = (
        BASE_DIR
        / "data/private/v2/processed"
        / "inventory_analytics.csv"
    )

    if not path.is_file():
        print("[SKIP] Local baseline unavailable.")
        return "SKIP"

    old = pd.read_csv(path)

    keys = ["item_name", "category", "unit"]

    columns = [
        "current_stock",
        "min_stock_threshold",
        "cost_price",
        "selling_price",
        "total_qty_in",
        "total_qty_out",
        "tx_in_count",
        "tx_out_count",
        "movement_category",
        "restock_status",
    ]

    if not set(keys + columns).issubset(old.columns):
        print("[REVIEW] CSV baseline missing required columns.")
        return "REVIEW"

    if (
        old.duplicated(keys).any()
        or inventory.duplicated(keys).any()
    ):
        print(
            "[REVIEW] Matching keys are not unique."
        )
        return "REVIEW"

    merged = old[keys + columns].merge(
        inventory[keys + columns],
        on=keys,
        how="outer",
        suffixes=("_csv", "_db"),
        indicator=True,
        validate="one_to_one",
    )

    matched = merged[
        merged["_merge"].eq("both")
    ]

    print("CSV items:", len(old))
    print("Database items:", len(inventory))
    print("Matched items:", len(matched))
    print(
        "Unmatched items:",
        len(merged) - len(matched),
    )

    total_mismatches = 0
    for col in columns:

        mismatches = (
            matched[f"{col}_csv"]
            .ne(matched[f"{col}_db"])
            .sum()
        )

        total_mismatches += int(mismatches)
        print(f"{col}: {mismatches} mismatches")

    if len(merged) != len(matched) or total_mismatches:
        print("[REVIEW] Baseline differences found; inspect before approval.")
        return "REVIEW"

    print("[PASS] All baseline items and compared attributes match.")
    return "PASS"


def test_edge_cases():

    print("\nE. SYNTHETIC EDGE CASE TESTS")

    categories = pd.DataFrame({
        "id": [1],
        "name": ["Test Category"],
    })

    items = pd.DataFrame({
        "id": [1, 2, 3, 4],
        "name": ["A", "B", "C", "D"],
        "category_id": [1, 1, 1, None],
        "unit": ["pcs"] * 4,
        "stock": [0, 1, 3, 9],
        "min_stock": [0, 3, 3, 3],
        "cost_price": [10000] * 4,
        "selling_price": [15000] * 4,
    })

    transactions = pd.DataFrame({
        "id": [1, 2],
        "item_id": [3, 4],
        "type": ["OUT", "IN"],
        "quantity": [7, 2],
        "total_cost": [70000, 20000],
        "transaction_date": [
            "2026-01-01",
            "2026-01-07",
        ],
    })

    snapshot = {
        "categories": categories,
        "items": items,
        "transactions": transactions,
    }

    result = build_analytics(snapshot)

    r = result[
        "restock_recommendations"
    ].set_index("item_id")

    check(
        r.loc["1", "urgency_rank"] == 1,
        "Zero stock urgency failed",
    )
    print("[PASS] Zero stock")

    check(
        r.loc["1", "recommended_order_qty"] == 0,
        "Zero minimum handling failed",
    )
    print("[PASS] Zero stock and zero minimum")

    check(
        r.loc["2", "recommended_order_qty"] == 2
        and pd.isna(
            r.loc["2", "estimated_days_left"]
        ),
        "No outflow handling failed",
    )
    print("[PASS] Item without OUT transactions")

    check(
        r.loc["3", "recommended_order_qty"] == 7
        and r.loc["3", "history_days"] == 7,
        "Minimum stock replenishment failed",
    )
    print("[PASS] Minimum stock and calendar gaps")

    check(
        r.loc["4", "recommended_order_qty"] == 0,
        "Safe stock handling failed",
    )
    print("[PASS] Safe stock")

    check(
        r.loc["4", "category"] == "Tanpa Kategori",
        "Missing category handling failed",
    )
    print("[PASS] Missing category")

    check(
        r.loc["1", "movement_category"] == "Slow-Moving"
        and r.loc["3", "movement_category"] == "Fast-Moving",
        "Zero median handling failed",
    )
    print("[PASS] Zero movement median")

    empty_snapshot = {
        **snapshot,
        "transactions": transactions.iloc[0:0].copy(),
    }

    empty_result = build_analytics(empty_snapshot)

    e = empty_result[
        "restock_recommendations"
    ].set_index("item_id")

    check(
        e["history_days"].eq(0).all()
        and e["avg_daily_out"].isna().all()
        and e.loc["2", "recommended_order_qty"] == 2,
        "Empty transaction history handling failed",
    )
    print("[PASS] Empty transaction history")

    invalid_transactions = transactions.copy()
    invalid_transactions.loc[0, "quantity"] = -1

    try:
        build_analytics({
            **snapshot,
            "transactions": invalid_transactions,
        })

    except AnalyticsTransformationError:
        print("[PASS] Invalid transaction rejected")

    else:
        raise AssertionError(
            "Invalid transaction was accepted"
        )


def test_extended_cases():
    """Cover every note, numeric ID ties, empty catalog and decimal prices."""
    print("\nF. EXTENDED SYNTHETIC TESTS")

    # Each tuple: item ID, stock, minimum, total OUT over seven days.
    scenarios = [
        (10, 2, 5, 7),  # below minimum with OUT
        (2, 2, 5, 7),   # same priority; numeric ID must come first
        (3, 0, 0, 0),   # zero stock and zero recommendation
        (4, 0, 2, 0),   # zero stock and positive recommendation
        (5, 3, 3, 0),   # minimum with no demand
        (6, 1, 3, 0),   # below minimum with no OUT
        (7, 3, 3, 7),   # minimum with OUT
        (8, 9, 3, 0),   # safe stock
        (9, 1, 3, 7),   # fewer days left than items 2 and 10
        (11, 2, 6, 7),  # same days left, greater stock gap
    ]
    categories = pd.DataFrame({"id": [1], "name": ["Test Category"]})
    items = pd.DataFrame([
        {
            "id": item_id, "name": f"Test {item_id}", "category_id": 1,
            "unit": "pcs", "stock": stock, "min_stock": minimum,
            "cost_price": Decimal("10666.67"),
            "selling_price": Decimal("12000.25"),
        }
        for item_id, stock, minimum, qty_out in scenarios
    ])
    rows = [
        {"id": item_id, "item_id": item_id, "type": "OUT", "quantity": qty_out,
         "total_cost": qty_out * Decimal("10666.67"), "transaction_date": "2026-01-01"}
        for item_id, stock, minimum, qty_out in scenarios if qty_out > 0
    ]
    rows.append({"id": 100, "item_id": 8, "type": "IN", "quantity": 1,
                 "total_cost": Decimal("10666.67"), "transaction_date": "2026-01-07"})
    transactions = pd.DataFrame(rows)
    snapshot = {"categories": categories, "items": items, "transactions": transactions}

    result = validate_snapshot(snapshot, verbose=False)
    restock = result["restock_recommendations"]
    check(restock["recommendation_note"].nunique() == 7, "Not all note conditions covered")
    check(restock["urgency_rank"].nunique() == 4, "Not all urgency levels covered")
    check(
        restock["item_id"].tolist() == ["4", "3", "9", "11", "2", "10", "6", "7", "5", "8"],
        "Synthetic priority order mismatch",
    )
    check(
        money(restock.set_index("item_id").loc["4", "estimated_restock_cost"])
        == Decimal("21333.34"),
        "Decimal restock cost mismatch",
    )
    print("[PASS] All seven recommendation notes and four urgency levels")
    print("[PASS] Priority ties, numeric IDs and missing days left")
    print("[PASS] Decimal price and restock cost")

    empty_history = {**snapshot, "transactions": transactions.iloc[0:0].copy()}
    validate_snapshot(empty_history, verbose=False)
    print("[PASS] Full validation without transaction history")

    empty_catalog = {
        "categories": categories.iloc[0:0].copy(),
        "items": items.iloc[0:0].copy(),
        "transactions": transactions.iloc[0:0].copy(),
    }
    validate_snapshot(empty_catalog, verbose=False)
    print("[PASS] Empty inventory catalog")


def main():

    print("=" * 65)
    print("BAKAS MOTOR - ANALYTICS VALIDATION")
    print("=" * 65)

    snapshot = load_database_snapshot()

    result = validate_snapshot(snapshot)

    baseline_status = compare_csv_baseline(
        result["inventory_analytics"]
    )

    test_edge_cases()
    test_extended_cases()

    print("\n" + "=" * 65)
    print("FINAL RESULT: AUTOMATED CHECKS PASSED")
    print(f"CSV BASELINE STATUS: {baseline_status}")
    if baseline_status == "REVIEW":
        print("CSV differences require manual review; live data may have changed.")
    elif baseline_status == "SKIP":
        print("Optional local CSV baseline was not available.")
    print("=" * 65)


if __name__ == "__main__":
    main()
