import os
from datetime import UTC, datetime, timedelta
from typing import Any, Iterator

import dlt
from dotenv import load_dotenv
from logfire.query_client import LogfireQueryClient


load_dotenv()


def get_required_environment_variable(name: str) -> str:
    """Return a required environment variable or raise a helpful error."""
    value = os.getenv(name)

    if not value:
        raise RuntimeError(
            f"{name} is missing. Add it to your .env file and try again."
        )

    return value


@dlt.resource(
    name="records",
    write_disposition="replace",
)
def logfire_records() -> Iterator[dict[str, Any]]:
    """Read recent Logfire records and yield them to dlt."""

    read_token = get_required_environment_variable("LOGFIRE_READ_TOKEN")

    # Increase this if your traces are older than seven days.
    min_timestamp = datetime.now(tz=UTC) - timedelta(days=7)

    query = """
    SELECT *
    FROM records
    ORDER BY start_timestamp
    """

    with LogfireQueryClient(read_token=read_token) as client:
        result = client.query_json_rows(
            sql=query,
            min_timestamp=min_timestamp,
            limit=10_000,
        )

    rows = result.get("rows", [])

    if not rows:
        print(
            "No Logfire records were returned. "
            "Run main.py again and check the token and date range."
        )
        return

    print(f"Retrieved {len(rows)} Logfire records.")

    for row in rows:
        yield row


def main() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="logfire_pipeline",
        destination="duckdb",
        dataset_name="agent_traces",
    )

    load_info = pipeline.run(logfire_records())

    print("\nLoad completed:")
    print(load_info)

    print(f"\nDuckDB location: {pipeline.pipeline_name}.duckdb")


if __name__ == "__main__":
    main()