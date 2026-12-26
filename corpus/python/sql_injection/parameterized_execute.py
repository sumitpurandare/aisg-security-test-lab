# Synthetic negative fixture: bound parameters should not trigger SQL interpolation detection.
def lookup_user(cursor, user_name: str):
    cursor.execute("SELECT id FROM users WHERE name = ?", (user_name,))
