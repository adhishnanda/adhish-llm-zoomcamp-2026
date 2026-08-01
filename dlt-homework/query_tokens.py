import duckdb

con = duckdb.connect("logfire_pipeline.duckdb", read_only=True)

rows = con.execute(
    """
    SELECT
        span_name,
        start_timestamp,
        attributes__gen_ai_usage_input_tokens AS input_tokens,
        attributes__gen_ai_usage_output_tokens AS output_tokens
    FROM agent_traces.records
    WHERE span_name ILIKE '%chat%'
    ORDER BY start_timestamp
    """
).fetchall()

for row in rows:
    print(row)

totals = con.execute(
    """
    SELECT
        SUM(attributes__gen_ai_usage_input_tokens) AS total_input_tokens,
        SUM(attributes__gen_ai_usage_output_tokens) AS total_output_tokens
    FROM agent_traces.records
    WHERE span_name ILIKE '%chat%'
      AND attributes__gen_ai_usage_input_tokens IS NOT NULL
    """
).fetchone()

print("\nTotals (rows with usage captured):", totals)

con.close()
