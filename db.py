import psycopg2
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

class Database:
    def __init__(self):
        self._conn = None

    def connect(self):
        if self._conn:
            return self._conn
        self._conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
        )
        return self._conn

    def close(self):
        try:
            if self._conn:
                self._conn.close()
        finally:
            self._conn = None
    def debug_info(self):
        conn = self.connect()
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user, inet_server_addr()::text, inet_server_port();")
            dbname, dbuser, addr, port = cur.fetchone()

            cur.execute("SHOW search_path;")
            search_path = cur.fetchone()[0]

        print("DEBUG DB => database:", dbname, "| user:", dbuser, "| server:", f"{addr}:{port}", "| search_path:", search_path)