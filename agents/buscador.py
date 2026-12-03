"""Agente BUSCADOR: carga candidatos de ofertas.

Por defecto lee un CSV (exportado de tu proveedor, afiliado o planilla propia).
Evita el scraping de sitios que lo prohiben: si tu proveedor tiene API oficial,
agrega aqui una funcion que devuelva la misma lista de dicts.
Columnas: nombre,url,precio_usd,envio_usd,categoria[,competidores_ar,precio_ar_ars]
"""
import pandas as pd
import db
from config import MAX_PRODUCTOS

OBLIGATORIAS = {"nombre", "precio_usd"}

def cargar_csv(ruta):
    df = pd.read_csv(ruta)
    faltan = OBLIGATORIAS - set(df.columns)
    if faltan:
        raise ValueError(f"Faltan columnas en el CSV: {faltan}")
    df = df.astype(object).where(pd.notnull(df), None).head(MAX_PRODUCTOS)
    nuevos = 0
    for fila in df.to_dict("records"):
        fila["envio_usd"] = fila.get("envio_usd") or 0
        if db.insertar(fila):
            nuevos += 1
    db.log("Buscador", "cargo candidatos", f"{nuevos} nuevos de {len(df)} filas")
    return nuevos
