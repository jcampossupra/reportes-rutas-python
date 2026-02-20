import bcrypt

class AuthService:
    def __init__(self, auth_repo):
        self.auth_repo = auth_repo

    def _limpiar_password(self, s: str) -> str:
        if s is None:
            return ""
        s = s.strip()
        for ch in ["\u200b", "\u200c", "\u200d", "\ufeff"]:
            s = s.replace(ch, "")
        s = s.replace("\r", "").replace("\n", "").replace("\t", "")
        return s

    def _bcrypt_verify(self, plain: str, hashed: str) -> bool:
        # bcrypt compara bytes
        plain_b = plain.encode("utf-8", errors="strict")

        # Compat PHP $2y$ -> bcrypt python acepta $2b$
        if hashed.startswith("$2y$"):
            hashed = "$2b$" + hashed[4:]

        hashed_b = hashed.encode("utf-8", errors="strict")

        # bcrypt limita a 72 bytes
        if len(plain_b) > 72:
            return False

        return bcrypt.checkpw(plain_b, hashed_b)

    def autenticar(self, login: str, password: str):
        row = self.auth_repo.find_user(login)
        if not row:
            return None

        user_id, name, username, email, password_db = row
        stored = "" if password_db is None else str(password_db)

        password = self._limpiar_password(password)

        print("DEBUG PASS => input_len_chars:", len(password),
              "| input_len_bytes:", len(password.encode("utf-8", "replace")),
              "| stored_prefix:", stored[:4], "| stored_len:", len(stored))

        # Texto plano (por si acaso)
        if stored == password:
            return {"id": user_id, "name": name, "username": username, "email": email}

        # bcrypt
        if stored.startswith("$2y$") or stored.startswith("$2a$") or stored.startswith("$2b$"):
            try:
                ok = self._bcrypt_verify(password, stored)
                print("DEBUG PASS => bcrypt.checkpw:", ok)
                if ok:
                    return {"id": user_id, "name": name, "username": username, "email": email}
                return None
            except Exception as e:
                print("DEBUG PASS => bcrypt ERROR:", e)
                return None

        print("DEBUG PASS => formato de password NO soportado")
        return None