import os
import sqlite3
from config import DB_PATH

def conn():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS productos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT, url TEXT, categoria TEXT,
            precio_usd REAL, envio_usd REAL,
            competidores_ar INTEGER, precio_ar_ars REAL,
            tipo TEXT, costo_ars REAL, precio_venta_ars REAL, margen REAL,
            estado TEXT DEFAULT 'nuevo', motivo TEXT, alerta TEXT, contenido TEXT,
            creado TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(nombre, url)
        );
        CREATE TABLE IF NOT EXISTS logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hora TEXT DEFAULT CURRENT_TIMESTAMP,
            agente TEXT, accion TEXT, detalle TEXT
        );
        """)

def log(agente, accion, detalle=""):
    with conn() as c:
        c.execute("INSERT INTO logs(agente, accion, detalle) VALUES (?,?,?)",
                  (agente, accion, str(detalle)))

def insertar(p):
    """Inserta un producto nuevo. Devuelve False si ya existia."""
    try:
        with conn() as c:
            c.execute(
                """INSERT INTO productos(nombre,url,categoria,precio_usd,envio_usd,
                   competidores_ar,precio_ar_ars) VALUES (?,?,?,?,?,?,?)""",
                (p["nombre"], p.get("url", ""), p.get("categoria", ""),
                 p["precio_usd"], p.get("envio_usd", 0),
                 p.get("competidores_ar"), p.get("precio_ar_ars")))
        return True
    except sqlite3.IntegrityError:
        return False

def actualizar(pid, **campos):
    if not campos:
        return
    cols = ", ".join(f"{k}=?" for k in campos)
    with conn() as c:
        c.execute(f"UPDATE productos SET {cols} WHERE id=?", (*campos.values(), pid))

def listar(estado=None):
    with conn() as c:
        if estado:
            rows = c.execute("SELECT * FROM productos WHERE estado=? ORDER BY id", (estado,))
        else:
            rows = c.execute("SELECT * FROM productos ORDER BY id")
        return [dict(r) for r in rows.fetchall()]

def ultimos_logs(n=200):
    with conn() as c:
        rows = c.execute("SELECT hora, agente, accion, detalle FROM logs ORDER BY id DESC LIMIT ?", (n,))
        return [dict(r) for r in rows.fetchall()]
