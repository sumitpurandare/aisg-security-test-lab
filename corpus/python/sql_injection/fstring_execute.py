# Synthetic positive fixture for AISG-PYTHON-SQL-INJECTION.
# This example is deliberately limited to a local, non-executed code pattern.
def lookup_user(cursor, user_name: str):
    query = f"SELECT id FROM users WHERE name = '{user_name}'"
    cursor.execute(query)
