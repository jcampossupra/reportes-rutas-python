QUERY_RUTAS = """
SELECT
    T0.id,
    T0.fecha,
    T0.direccion,
    T0.detalle,
    T0.contacto,
    T0.telefono,
    T0.fecha_tope,
    T0.hora_tope,
    T0.estado,
    T0.prioridad,
    T0.prioridad_adm,
    T0.referencia,
    T0.observacion,
    T1.name  "usuario_nombre",
    T2.descripcion  "punto_gestion_descripcion",
    T3.nombre  "sector_nombre"
FROM administracion.ru_rutas T0
LEFT JOIN seguridad.users T1
       ON T1.id = T0.user_id
LEFT JOIN administracion.ru_puntos_gestiones T2
       ON T2.id = T0.punto_gestion_id
LEFT JOIN administracion.ru_sectores T3
       ON T3.id = T0.sector_id
WHERE T0.created_at >= %(desde)s
  AND T0.created_at <  %(hasta)s
ORDER BY T0.created_at DESC, T0.id DESC;
"""

class RutasRepository:
    def __init__(self, db):
        self.db = db

    def listar_por_rango(self, desde: str, hasta: str):
        conn = self.db.connect()
        with conn.cursor() as cur:
            cur.execute(QUERY_RUTAS, {"desde": desde, "hasta": hasta})
            rows = cur.fetchall()
            colnames = [d[0] for d in cur.description]
        return rows, colnames
