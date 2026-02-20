from datetime import datetime, timedelta

def parse_yyyy_mm_dd(value: str) -> datetime:
    return datetime.strptime(value.strip(), "%Y-%m-%d")

class RutasService:
    def __init__(self, rutas_repo):
        self.rutas_repo = rutas_repo

    def listar(self, desde_ymd: str, hasta_ymd: str):
        desde_dt = parse_yyyy_mm_dd(desde_ymd)
        hasta_dt = parse_yyyy_mm_dd(hasta_ymd)

        desde = desde_dt.strftime("%Y-%m-%d 00:00:00")
        hasta = (hasta_dt.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)).strftime("%Y-%m-%d 00:00:00")

        rows, colnames = self.rutas_repo.listar_por_rango(desde, hasta)
        return rows, colnames, desde, hasta
