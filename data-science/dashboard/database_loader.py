
"""
Bakas Motor - Business Analytics Dashboard
PostgreSQL Database Loader

Responsibilities:
- Load database configuration securely.
- Establish a verified PostgreSQL connection.
- Enforce read-only database transactions.
- Retrieve consistent inventory data snapshots.
- Return raw database tables as Pandas DataFrames.
"""

import os
from pathlib import Path

import certifi
import pandas as pd
import psycopg

from dotenv import dotenv_values
from psycopg.conninfo import conninfo_to_dict


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BASE_DIR / ".env"

DATABASE_KEY = "DASHBOARD_DATABASE_URL"
EXPECTED_DATABASE_ROLE = "readonly_user1"

CONNECT_TIMEOUT = 10
STATEMENT_TIMEOUT = "30s"


# ============================================================
# DATABASE QUERIES
# ============================================================

CATEGORIES_QUERY = """
    SELECT
        id,
        name
    FROM public.categories
    ORDER BY id
"""


ITEMS_QUERY = """
    SELECT
        id,
        name,
        category_id,
        unit,
        stock,
        min_stock,
        cost_price,
        selling_price
    FROM public.items
    ORDER BY id
"""


TRANSACTIONS_QUERY = """
    SELECT
        id,
        item_id,
        type,
        quantity,
        total_cost,
        transaction_date
    FROM public.transactions
    ORDER BY transaction_date, id
"""


# ============================================================
# CUSTOM EXCEPTION
# ============================================================

class DatabaseLoaderError(RuntimeError):
    """Raised when database loading or validation fails."""


# ============================================================
# DATABASE CONFIGURATION
# ============================================================


def get_database_url() -> str:
    """Read database configuration from the environment or local .env."""

    database_url = os.environ.get(DATABASE_KEY)

    if database_url is None:
        if not ENV_PATH.is_file():
            raise DatabaseLoaderError(
                "Database configuration not found. "
                "Set DASHBOARD_DATABASE_URL or provide a local .env file."
            )

        config = dotenv_values(
            ENV_PATH,
            interpolate=False,
        )

        database_url = config.get(DATABASE_KEY)

    database_url = (database_url or "").strip()

    if not database_url:
        raise DatabaseLoaderError(
            "Database credential is not configured."
        )

    try:
        params = conninfo_to_dict(database_url)

    except Exception:
        raise DatabaseLoaderError(
            "Invalid database connection configuration."
        ) from None

    if params.get("user") != EXPECTED_DATABASE_ROLE:
        raise DatabaseLoaderError(
            "Unexpected database account."
        )

    return database_url

# ============================================================
# DATABASE CONNECTION
# ============================================================

def create_database_connection():
    """Establish a secure PostgreSQL connection."""

    database_url = get_database_url()

    return psycopg.connect(
        database_url,
        sslmode="verify-full",
        sslrootcert=certifi.where(),
        channel_binding="require",
        gssencmode="disable",
        connect_timeout=CONNECT_TIMEOUT,
        autocommit=True,
    )


# ============================================================
# DATAFRAME QUERY HELPER
# ============================================================

def query_dataframe(
    connection,
    query: str,
) -> pd.DataFrame:
    """Execute a SELECT query and return a DataFrame."""

    with connection.cursor() as cursor:
        cursor.execute(query)

        columns = [
            column.name
            for column in cursor.description
        ]

        records = cursor.fetchall()

    return pd.DataFrame.from_records(
        records,
        columns=columns,
    )


# ============================================================
# DATABASE SNAPSHOT
# ============================================================

def load_database_snapshot() -> dict[str, pd.DataFrame]:
    """
    Retrieve all required dashboard tables using one
    consistent, read-only database transaction.
    """

    stage = "Database connection"

    try:
        with create_database_connection() as connection:

            stage = "Read-only transaction setup"

            with connection.transaction():

                connection.execute(
                    """
                    SET TRANSACTION
                        ISOLATION LEVEL REPEATABLE READ,
                        READ ONLY
                    """
                )

                connection.execute(
                    "SET LOCAL statement_timeout = '30s'"
                )

                stage = "Database session validation"

                session = connection.execute(
                    """
                    SELECT
                        current_user,
                        current_setting(
                            'transaction_read_only'
                        ),
                        current_setting(
                            'transaction_isolation'
                        )
                    """
                ).fetchone()

                if session is None:
                    raise DatabaseLoaderError(
                        "Database session validation failed."
                    )

                role, read_only, isolation = session

                if role != EXPECTED_DATABASE_ROLE:
                    raise DatabaseLoaderError(
                        "Unexpected connected database role."
                    )

                if read_only != "on":
                    raise DatabaseLoaderError(
                        "Read-only transaction is not active."
                    )

                if isolation != "repeatable read":
                    raise DatabaseLoaderError(
                        "Unexpected transaction isolation."
                    )

                # Retrieve the required tables.

                stage = "Categories query"

                categories = query_dataframe(
                    connection,
                    CATEGORIES_QUERY,
                )

                stage = "Items query"

                items = query_dataframe(
                    connection,
                    ITEMS_QUERY,
                )

                stage = "Transactions query"

                transactions = query_dataframe(
                    connection,
                    TRANSACTIONS_QUERY,
                )

        return {
            "categories": categories,
            "items": items,
            "transactions": transactions,
        }

    except DatabaseLoaderError:
        raise

    except psycopg.Error as error:
        raise DatabaseLoaderError(
            f"{stage} failed. "
            f"Error type: {type(error).__name__}. "
            f"SQLSTATE: {error.sqlstate or 'N/A'}."
        ) from None

    except Exception as error:
        raise DatabaseLoaderError(
            f"{stage} failed. "
            f"Error type: {type(error).__name__}."
        ) from None
