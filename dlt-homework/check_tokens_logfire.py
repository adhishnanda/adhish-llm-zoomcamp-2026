import json
import os
from datetime import UTC, datetime, timedelta
from typing import Any

from dotenv import load_dotenv
from logfire.query_client import LogfireQueryClient


load_dotenv()


def parse_json(value: Any) -> Any:
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value

    return value


def main() -> None:
    read_token = os.getenv("LOGFIRE_READ_TOKEN")

    if not read_token:
        raise RuntimeError(
            "LOGFIRE_READ_TOKEN is missing from the .env file."
        )

    query = """
    SELECT
        trace_id,
        span_name,
        message,
        start_timestamp,
        attributes
    FROM records
    WHERE start_timestamp >= now() - interval '7 days'
      AND span_name ILIKE '%chat%'
    ORDER BY start_timestamp DESC
    LIMIT 50
    """

    with LogfireQueryClient(read_token=read_token) as client:
        result = client.query_json_rows(
            sql=query,
            min_timestamp=datetime.now(tz=UTC) - timedelta(days=7),
            limit=50,
        )

    rows = result.get("rows", [])

    print(f"Chat spans returned: {len(rows)}\n")

    if not rows:
        print("No chat spans were found.")
        return

    for index, row in enumerate(rows, start=1):
        attributes = parse_json(row.get("attributes") or {})

        print("=" * 100)
        print(f"CHAT SPAN {index}")
        print("=" * 100)
        print("trace_id:", row.get("trace_id"))
        print("span_name:", row.get("span_name"))
        print("message:", row.get("message"))
        print("start_timestamp:", row.get("start_timestamp"))
        print("\nATTRIBUTE KEYS:")

        if isinstance(attributes, dict):
            for key in sorted(attributes):
                print(f"- {key}")

            print("\nFULL ATTRIBUTES:")
            print(
                json.dumps(
                    attributes,
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                )
            )
        else:
            print(attributes)

        print()


if __name__ == "__main__":
    main()