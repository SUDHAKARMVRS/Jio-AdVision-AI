from groq import Groq
import pandas as pd

client = Groq(api_key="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")

# -------------------------
# SQL EXECUTION
# -------------------------
def run_sql(query, conn):
    try:
        return pd.read_sql(query, conn)
    except Exception as e:
        return str(e)

# -------------------------
# QUERY → SQL → ANSWER
# -------------------------
def answer_query(user_question, conn):

    # Step 1: Convert question → SQL
    prompt_sql = f"""
    You are a PostgreSQL expert.

    Table: brand_detections

    Columns:
    brand_name, placement, match_moment, duration_sec

    Convert this question into SQL:

    {user_question}

    Only return SQL query.
    """

    sql_response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt_sql}]
    )

    raw_sql = sql_response.choices[0].message.content.strip()
    sql_query = clean_sql(raw_sql)
    print("Generated SQL:", sql_query)  # debug

    # Step 2: Execute SQL
    result = run_sql(sql_query, conn)

    # Step 3: Convert result → human answer
    prompt_answer = f"""
    Question: {user_question}

    SQL Result:
    {result}

    Give a clear explanation.
    """

    final_response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt_answer}]
    )

    return final_response.choices[0].message.content

def clean_sql(query):
    query = query.strip()

    # Remove markdown ```sql ... ```
    if query.startswith("```"):
        query = query.replace("```sql", "").replace("```", "").strip()

    return query