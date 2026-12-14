
"""
Bakas Motor - Business Analytics Dashboard
Integrated PostgreSQL Database Validation

Validation scope:
1. Database account and table permissions.
2. Database schema and constraints.
3. Data quality and inventory statistics.

All database queries are executed in a read-only transaction.
"""

import os
from pathlib import Path

import certifi
import psycopg
from dotenv import dotenv_values
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row


BASE_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BASE_DIR / ".env"
DATABASE_KEY = "DASHBOARD_DATABASE_URL"
EXPECTED_ROLE = "readonly_user1"

EXPECTED_SCHEMA = {
    "categories": {
        "id", "name", "created_at", "updated_at"
    },
    "items": {
        "id", "name", "category_id", "unit",
        "stock", "min_stock", "cost_price",
        "selling_price", "created_at", "updated_at"
    },
    "transactions": {
        "id", "user_id", "item_id", "type",
        "quantity", "total_cost", "transaction_date",
        "created_at", "updated_at"
    },
}

TABLES = list(EXPECTED_SCHEMA)


def section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def print_metrics(metrics):
    for key, value in metrics.items():
        print(f"{key}: {value}")


def validate_permissions(conn):
    section("4.3 - DATABASE PERMISSION VALIDATION")

    role = conn.execute(
        """
        SELECT
            current_user AS role_name,
            current_setting('transaction_read_only')
                AS transaction_read_only,
            rolsuper AS is_superuser,
            rolcreaterole AS can_create_role,
            rolcreatedb AS can_create_database,
            rolreplication AS can_replicate,
            rolbypassrls AS can_bypass_rls
        FROM pg_roles
        WHERE rolname = current_user
        """
    ).fetchone()

    print_metrics(role)

    role_ok = (
        role["role_name"] == EXPECTED_ROLE
        and role["transaction_read_only"] == "on"
        and not any([
            role["is_superuser"],
            role["can_create_role"],
            role["can_create_database"],
            role["can_replicate"],
            role["can_bypass_rls"],
        ])
    )

    permissions = conn.execute(
        """
        SELECT
            n.nspname AS schema_name,
            c.relname AS table_name,
            has_table_privilege(c.oid, 'SELECT')
                AS can_select,
            has_any_column_privilege(c.oid, 'INSERT')
                AS can_insert,
            has_any_column_privilege(c.oid, 'UPDATE')
                AS can_update,
            has_table_privilege(c.oid, 'DELETE')
                AS can_delete,
            has_table_privilege(c.oid, 'TRUNCATE')
                AS can_truncate,
            has_table_privilege(c.oid, 'TRIGGER')
                AS can_create_trigger,
            pg_has_role(c.relowner, 'MEMBER')
                AS owner_role_member
        FROM pg_class c
        JOIN pg_namespace n
            ON n.oid = c.relnamespace
        WHERE n.nspname = 'public'
          AND c.relkind IN ('r', 'p')
          AND c.relname = ANY(%s)
        ORDER BY c.relname
        """,
        (TABLES,),
    ).fetchall()

    permissions_ok = len(permissions) == len(TABLES)

    for row in permissions:
        print("\nTable:", row["table_name"])
        print_metrics(row)

        table_ok = (
            row["can_select"]
            and not any([
                row["can_insert"],
                row["can_update"],
                row["can_delete"],
                row["can_truncate"],
                row["can_create_trigger"],
                row["owner_role_member"],
            ])
        )

        print("Table permission check:",
              "PASS" if table_ok else "FAIL")

        permissions_ok = permissions_ok and table_ok

    if len(permissions) != len(TABLES):
        print("[FAIL] Expected tables not found in public schema.")

    schema_access = conn.execute(
        """
        SELECT
            has_schema_privilege('public', 'USAGE')
                AS schema_usage,
            has_schema_privilege('public', 'CREATE')
                AS schema_create,
            has_database_privilege(
                current_database(), 'CREATE'
            ) AS database_create
        """
    ).fetchone()

    print("\nSchema and database privileges:")
    print_metrics(schema_access)

    scope_ok = (
        schema_access["schema_usage"]
        and not schema_access["schema_create"]
        and not schema_access["database_create"]
    )

    result = role_ok and permissions_ok and scope_ok

    print("\nPERMISSION VALIDATION:",
          "PASSED" if result else "FAILED")

    return result


def validate_schema(conn):
    section("4.4 - DATABASE SCHEMA VALIDATION")

    columns = conn.execute(
        """
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = ANY(%s)
        ORDER BY table_name, ordinal_position
        """,
        (TABLES,),
    ).fetchall()

    schema_ok = True

    for table in TABLES:
        print(f"\nTABLE: {table}")

        table_columns = [
            row for row in columns
            if row["table_name"] == table
        ]

        actual_columns = {
            row["column_name"]
            for row in table_columns
        }

        for row in table_columns:
            print(
                f"  {row['column_name']:<22}"
                f"{row['data_type']:<30}"
                f"Nullable: {row['is_nullable']}"
            )

        missing = EXPECTED_SCHEMA[table] - actual_columns
        additional = actual_columns - EXPECTED_SCHEMA[table]

        print("Missing columns:", sorted(missing))
        print("Additional columns:", sorted(additional))

        if missing:
            schema_ok = False

    print("\nPRIMARY KEY AND FOREIGN KEY CONSTRAINTS")

    constraints = conn.execute(
        """
        SELECT
            c.relname AS table_name,
            con.conname AS constraint_name,
            pg_get_constraintdef(con.oid)
                AS constraint_definition
        FROM pg_constraint con
        JOIN pg_class c
            ON c.oid = con.conrelid
        JOIN pg_namespace n
            ON n.oid = c.relnamespace
        WHERE n.nspname = 'public'
          AND c.relname = ANY(%s)
          AND con.contype IN ('p', 'f')
        ORDER BY c.relname, con.contype, con.conname
        """,
        (TABLES,),
    ).fetchall()

    for row in constraints:
        print(
            f"{row['table_name']} | "
            f"{row['constraint_name']} | "
            f"{row['constraint_definition']}"
        )

    print("\nREQUIRED COLUMN VALIDATION:",
          "PASSED" if schema_ok else "FAILED")

    return schema_ok


def validate_data_quality(conn):
    section("4.5 - DATABASE DATA QUALITY VALIDATION")

    print("\nA. CATEGORY DATA")

    categories = conn.execute(
        """
        SELECT
            COUNT(*) AS total_categories,
            COUNT(*) - COUNT(DISTINCT id) FILTER (WHERE id > 0)
                AS invalid_or_duplicate_ids,
            COUNT(*) FILTER (
                WHERE name IS NULL OR TRIM(name) = ''
            ) AS missing_category_names
        FROM public.categories
        """
    ).fetchone()

    print_metrics(categories)

    print("\nB. ITEM DATA")

    items = conn.execute(
        """
        SELECT
            COUNT(*) AS total_items,
            COUNT(*) - COUNT(DISTINCT id) FILTER (WHERE id > 0)
                AS invalid_or_duplicate_ids,
            COUNT(*) FILTER (
                WHERE name IS NULL OR TRIM(name) = ''
            ) AS missing_item_names,
            COUNT(*) FILTER (
                WHERE category_id IS NULL
            ) AS missing_category_ids,
            COUNT(*) FILTER (
                WHERE unit IS NULL OR TRIM(unit) = ''
            ) AS missing_units,
            COUNT(*) FILTER (
                WHERE stock IS NULL
                   OR min_stock IS NULL
                   OR cost_price IS NULL
                   OR selling_price IS NULL
            ) AS missing_inventory_values,
            COUNT(*) FILTER (
                WHERE stock < 0
            ) AS negative_stock,
            COUNT(*) FILTER (
                WHERE min_stock < 0
            ) AS negative_min_stock,
            COUNT(*) FILTER (
                WHERE cost_price < 0
                   OR selling_price < 0
            ) AS negative_prices,
            COUNT(*) FILTER (
                WHERE selling_price < cost_price
            ) AS selling_below_cost,
            COUNT(*) FILTER (
                WHERE stock <= min_stock
            ) AS items_need_restock,
            COUNT(*) FILTER (
                WHERE stock = 0
            ) AS out_of_stock_items,
            COALESCE(SUM(stock), 0)
                AS total_current_stock
        FROM public.items
        """
    ).fetchone()

    print_metrics(items)

    print("\nC. TRANSACTION DATA")

    transactions = conn.execute(
        """
        SELECT
            COUNT(*) AS total_transactions,
            COUNT(*) - COUNT(DISTINCT id) FILTER (WHERE id > 0)
                AS invalid_or_duplicate_ids,
            COUNT(*) FILTER (
                WHERE item_id IS NULL
            ) AS missing_item_ids,
            COUNT(*) FILTER (
                WHERE type IS NULL
                   OR type::text NOT IN ('IN', 'OUT')
            ) AS invalid_transaction_types,
            COUNT(*) FILTER (
                WHERE quantity IS NULL OR quantity <= 0
            ) AS invalid_quantities,
            COUNT(*) FILTER (
                WHERE total_cost IS NULL OR total_cost < 0
            ) AS invalid_total_cost,
            COUNT(*) FILTER (
                WHERE transaction_date IS NULL
            ) AS missing_transaction_dates,
            MIN(transaction_date) AS earliest_transaction,
            MAX(transaction_date) AS latest_transaction,
            COUNT(DISTINCT transaction_date::date)
                AS active_transaction_days
        FROM public.transactions
        """
    ).fetchone()

    print_metrics(transactions)

    print("\nD. TRANSACTION MOVEMENT SUMMARY")

    movements = conn.execute(
        """
        SELECT
            type::text AS transaction_type,
            COUNT(*) AS transaction_count,
            COALESCE(SUM(quantity), 0)
                AS total_quantity,
            COALESCE(SUM(total_cost), 0)
                AS recorded_total_cost
        FROM public.transactions
        GROUP BY type
        ORDER BY type
        """
    ).fetchall()

    for row in movements:
        print_metrics(row)
        print("-" * 40)

    print("\nE. REFERENTIAL INTEGRITY")

    integrity = conn.execute(
        """
        SELECT
            (
                SELECT COUNT(*)
                FROM public.items i
                LEFT JOIN public.categories c
                    ON i.category_id = c.id
                WHERE i.category_id IS NOT NULL
                  AND c.id IS NULL
            ) AS orphan_category_references,
            (
                SELECT COUNT(*)
                FROM public.transactions t
                LEFT JOIN public.items i
                    ON t.item_id = i.id
                WHERE t.item_id IS NOT NULL
                  AND i.id IS NULL
            ) AS orphan_item_references
        """
    ).fetchone()

    print_metrics(integrity)

    print("\nF. INVENTORY FINANCIAL SUMMARY")

    financial = conn.execute(
        """
        SELECT
            COALESCE(
                SUM(stock::numeric * cost_price), 0
            ) AS inventory_cost_value,
            COALESCE(
                SUM(stock::numeric * selling_price), 0
            ) AS potential_retail_value,
            COALESCE(
                SUM(
                    stock::numeric *
                    (selling_price - cost_price)
                ), 0
            ) AS potential_gross_profit
        FROM public.items
        """
    ).fetchone()

    print_metrics(financial)

    # Determine data quality status automatically.
    checks = {
        "Categories: invalid or duplicate IDs": categories["invalid_or_duplicate_ids"],
        "Categories: missing names": categories["missing_category_names"],
        "Items: invalid or duplicate IDs": items["invalid_or_duplicate_ids"],
        "Items: missing names": items["missing_item_names"],
        "Items: missing units": items["missing_units"],
        "Items: missing inventory values": items["missing_inventory_values"],
        "Items: negative stock": items["negative_stock"],
        "Items: negative minimum stock": items["negative_min_stock"],
        "Items: negative prices": items["negative_prices"],
        "Transactions: invalid or duplicate IDs": transactions["invalid_or_duplicate_ids"],
        "Transactions: missing item IDs": transactions["missing_item_ids"],
        "Transactions: invalid types": transactions["invalid_transaction_types"],
        "Transactions: invalid quantities": transactions["invalid_quantities"],
        "Transactions: invalid total cost": transactions["invalid_total_cost"],
        "Transactions: missing dates": transactions["missing_transaction_dates"],
        "Orphan category references": integrity["orphan_category_references"],
        "Orphan item references": integrity["orphan_item_references"],
    }

    warnings = {
        "Items without category": items["missing_category_ids"],
        "Items selling below cost": items["selling_below_cost"],
        "Empty category catalog": int(categories["total_categories"] == 0),
        "Empty inventory catalog": int(items["total_items"] == 0),
        "Empty transaction history": int(transactions["total_transactions"] == 0),
    }

    print("\nG. AUTOMATED DATA QUALITY CHECKS")

    for label, count in checks.items():
        print(f"[{'PASS' if count == 0 else 'FAIL'}] {label}: {count}")

    for label, count in warnings.items():
        if count > 0:
            print(f"[WARNING] {label}: {count}")

    financial_ok = (
        financial["potential_retail_value"]
        - financial["inventory_cost_value"]
        == financial["potential_gross_profit"]
    )

    print(f"[{'PASS' if financial_ok else 'FAIL'}] Financial consistency")

    result = all(count == 0 for count in checks.values()) and financial_ok

    print("\nDATA QUALITY VALIDATION:", "PASSED" if result else "FAILED")

    return result

def main():
    stage = "Environment configuration"

    try:
        section("BAKAS MOTOR - DATABASE VALIDATION")

        database_url = os.environ.get(DATABASE_KEY)

        if database_url is None:
            if not ENV_PATH.is_file():
                print("[FAIL] Database configuration not found.")
                print(
                    "Set DASHBOARD_DATABASE_URL "
                    "or provide a local .env file."
                )
                return 1

            config = dotenv_values(
                ENV_PATH,
                interpolate=False,
            )
            database_url = config.get(DATABASE_KEY)
            config_source = "Local .env file"
        else:
            config_source = "Environment variable"

        database_url = (database_url or "").strip()

        if not database_url:
            print("[FAIL] Database credential not configured.")
            return 1

        print(f"[PASS] Configuration source: {config_source}.")

        params = conninfo_to_dict(database_url)

        if params.get("user") != EXPECTED_ROLE:
            print("[FAIL] Unexpected database account.")
            return 1

        stage = "Database connection"

        with psycopg.connect(
            database_url,
            sslmode="verify-full",
            sslrootcert=certifi.where(),
            channel_binding="require",
            gssencmode="disable",
            connect_timeout=10,
            autocommit=True,
            row_factory=dict_row,
        ) as conn:

            print("[PASS] Secure database connection established.")

            with conn.transaction():

                conn.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )

                conn.execute(
                    "SET LOCAL statement_timeout = '30s'"
                )

                stage = "Permission validation"

                if not validate_permissions(conn):
                    print("[STOP] Permission review required.")
                    return 1

                stage = "Schema validation"

                if not validate_schema(conn):
                    print("[STOP] Schema review required.")
                    return 1

                stage = "Data quality validation"

                if not validate_data_quality(conn):
                    print("[STOP] Data quality review required.")
                    return 1

        section("FINAL RESULT")

        print("[PASS] Permission checks completed.")
        print("[PASS] Required column checks completed.")
        print("[PASS] Automated data quality checks passed.")
        print("[PASS] Database connection closed.")
        print("FINAL RESULT: AUTOMATED DATABASE CHECKS PASSED")
        print("Schema types, nullability and constraints require manual review.")

        return 0

    except psycopg.Error as error:
        print(f"\n[FAIL] Stage: {stage}")
        print(f"Error type: {type(error).__name__}")
        print(f"SQLSTATE: {error.sqlstate or 'N/A'}")
        print("Error details hidden to protect credentials.")
        return 1

    except Exception as error:
        print(f"\n[FAIL] Stage: {stage}")
        print(f"Error type: {type(error).__name__}")
        print("Error details hidden to protect credentials.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
