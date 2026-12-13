
"""
Bakas Motor - Business Analytics Dashboard
PostgreSQL Connection Validation Script

Purpose:
- Validate database environment configuration.
- Test PostgreSQL connectivity and authentication.
- Enforce TLS certificate and hostname verification.
- Execute a simple query in a read-only transaction.
- Prevent database credentials from appearing in logs.
"""

import os
from pathlib import Path

import certifi
import psycopg
from dotenv import dotenv_values
from psycopg.conninfo import conninfo_to_dict


BASE_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BASE_DIR / ".env"
DATABASE_KEY = "DASHBOARD_DATABASE_URL"


def main():
    print("=" * 60)
    print("BAKAS MOTOR - POSTGRESQL CONNECTION TEST")
    print("=" * 60)

    stage = "Environment configuration"

    try:

        # 1. Validate environment configuration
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
            print("[FAIL] Database credential is not configured.")
            return 1

        print(f"[PASS] Configuration source: {config_source}.")
        print("[PASS] Database credential configured.")

        # 2. Validate connection parameters
        stage = "Connection parameter validation"

        connection_params = conninfo_to_dict(database_url)

        if connection_params.get("user") != "readonly_user1":
            print("[FAIL] Unexpected database account.")
            return 1

        print("[PASS] Connection string parsed.")
        print("[PASS] Expected database account configured.")

        # 3. Establish secure PostgreSQL connection
        stage = "Database connection"

        print("\nConnecting to PostgreSQL...")

        with psycopg.connect(
            database_url,
            sslmode="verify-full",
            sslrootcert=certifi.where(),
            channel_binding="require",
            gssencmode="disable",
            connect_timeout=10,
            autocommit=True,
        ) as conn:

            print("[PASS] Database connection established.")
            print("[PASS] TLS verification successful.")
            print("[PASS] Database authentication successful.")

            # 4. Execute a read-only test transaction
            stage = "Read-only transaction test"

            with conn.transaction():

                conn.execute(
                    "SET TRANSACTION READ ONLY"
                )

                result = conn.execute(
                    """
                    SELECT
                        1,
                        current_user,
                        current_setting('transaction_read_only')
                    """
                ).fetchone()

                if result is None:
                    print("[FAIL] No query result returned.")
                    return 1

                query_result, current_role, read_only = result

                query_ok = query_result == 1
                role_ok = current_role == "readonly_user1"
                transaction_ok = read_only == "on"

                print(
                    f"[{'PASS' if query_ok else 'FAIL'}] "
                    "SELECT 1 query validation."
                )

                print(
                    f"[{'PASS' if role_ok else 'FAIL'}] "
                    "Connected database account validation."
                )

                print(
                    f"[{'PASS' if transaction_ok else 'FAIL'}] "
                    "Read-only transaction validation."
                )

                if not all(
                    [query_ok, role_ok, transaction_ok]
                ):
                    return 1

        print("[PASS] Database connection closed.")

        print("\n" + "=" * 60)
        print("FINAL RESULT: CONNECTION TEST PASSED")
        print("=" * 60)

        return 0

    except psycopg.Error as error:
        print(f"\n[FAIL] Stage: {stage}")
        print(f"Error type: {type(error).__name__}")
        print(f"SQLSTATE: {error.sqlstate or 'N/A'}")
        print("Error details hidden to protect credentials.")
        print("FINAL RESULT: CONNECTION TEST FAILED")

        return 1

    except Exception as error:
        print(f"\n[FAIL] Stage: {stage}")
        print(f"Error type: {type(error).__name__}")
        print("Error details hidden to protect credentials.")
        print("FINAL RESULT: CONNECTION TEST FAILED")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
