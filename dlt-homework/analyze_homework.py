from pathlib import Path

import duckdb


DATABASE_PATH = Path("logfire_pipeline.duckdb")
SCHEMA_NAME = "agent_traces"


def print_query(
    connection: duckdb.DuckDBPyConnection,
    title: str,
    query: str,
) -> None:
    print(f"\n{'=' * 80}")
    print(title)
    print("=" * 80)

    result = connection.execute(query)

    columns = [description[0] for description in result.description]
    rows = result.fetchall()

    print(columns)

    for row in rows:
        print(row)


def main() -> None:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"{DATABASE_PATH} was not found. Run load_logfire.py first."
        )

    connection = duckdb.connect(str(DATABASE_PATH), read_only=True)

    try:
        print_query(
            connection,
            "Question 2: Number of tables",
            f"""
            SELECT COUNT(*) AS table_count
            FROM information_schema.tables
            WHERE table_schema = '{SCHEMA_NAME}'
            """,
        )

        print_query(
            connection,
            "All tables created by dlt",
            f"""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = '{SCHEMA_NAME}'
            ORDER BY table_name
            """,
        )

        print_query(
            connection,
            "Columns in the main records table",
            f"""
            SELECT
                column_name,
                data_type
            FROM information_schema.columns
            WHERE table_schema = '{SCHEMA_NAME}'
              AND table_name = 'records'
            ORDER BY ordinal_position
            """,
        )
    finally:
        connection.close()


if __name__ == "__main__":
    main()