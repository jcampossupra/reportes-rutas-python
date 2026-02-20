QUERY_LOGIN = """
SELECT
    T0.id,
    T0.name,
    T0.username,
    T0.email,
    T0."password"
FROM seguridad.users T0
WHERE (LOWER(TRIM(T0.username)) = LOWER(TRIM(%(login)s))
    OR LOWER(TRIM(T0.email))    = LOWER(TRIM(%(login)s)))
LIMIT 1;
"""

class AuthRepository:
    def __init__(self, db):
        self.db = db

    def find_user(self, login: str):
        conn = self.db.connect()
        with conn.cursor() as cur:
            cur.execute(QUERY_LOGIN, {"login": login})
            row = cur.fetchone()

        if not row:
            print(f"DEBUG LOGIN => usuario NO encontrado para login='{login}'")
            return None

        user_id, name, username, email, password_db = row
        pwd_str = "" if password_db is None else str(password_db)

        # NO imprimimos la clave, solo prefijo y largo
        print("DEBUG LOGIN => usuario encontrado:",
              {"id": user_id, "username": username, "email": email})
        print("DEBUG LOGIN => password_db => len:", len(pwd_str), "| prefix:", pwd_str[:4])

        return row