import sqlite3
import pandas as pd


connection = sqlite3.connect("traces.db")

# Q5
q5 = pd.read_sql_query(
    """
    SELECT
        name,
        SUM(end_time - start_time) / 1000000.0 AS total_duration_ms
    FROM spans
    WHERE name != 'rag'
    GROUP BY name
    ORDER BY total_duration_ms DESC
    """,
    connection,
)

print("Q5: Total duration by span type")
print(q5)
print()

# Q6
q6 = pd.read_sql_query(
    """
    SELECT input_tokens
    FROM spans
    WHERE name = 'llm'
    ORDER BY start_time
    """,
    connection,
)

print("Q6: Input tokens for each LLM run")
print(q6)

if len(q6) >= 4:
    first_four = q6["input_tokens"].head(4)

    minimum = first_four.min()
    maximum = first_four.max()
    variation_percent = ((maximum - minimum) / minimum) * 100

    print()
    print("First four runs:", first_four.tolist())
    print(f"Minimum: {minimum}")
    print(f"Maximum: {maximum}")
    print(f"Variation: {variation_percent:.2f}%")

connection.close()