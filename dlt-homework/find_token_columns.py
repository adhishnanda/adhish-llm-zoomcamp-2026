from pathlib import Path

import duckdb


DATABASE_PATH = Path("logfire_pipeline.duckdb")
SCHEMA_NAME = "agent_traces"


def main() -> None:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"{DATABASE_PATH} was not found. Run load_logfire.py first."
        )

    connection = duckdb.connect(str(DATABASE_PATH), read_only=True)

    try:
        query = f"""
        SELECT
            table_name,
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_schema = '{SCHEMA_NAME}'
          AND (
              lower(table_name) LIKE '%usage%'
              OR lower(table_name) LIKE '%token%'
              OR lower(table_name) LIKE '%attribute%'
              OR lower(column_name) LIKE '%usage%'
              OR lower(column_name) LIKE '%token%'
              OR lower(column_name) LIKE '%attribute%'
          )
        ORDER BY table_name, ordinal_position
        """

        rows = connection.execute(query).fetchall()

        if not rows:
            print("No obvious token-related columns were found.")
            return

        print("Potential token-related columns:\n")

        for table_name, column_name, data_type in rows:
            print(
                f"{SCHEMA_NAME}.{table_name} | "
                f"{column_name} | {data_type}"
            )
    finally:
        connection.close()


if __name__ == "__main__":
    main()