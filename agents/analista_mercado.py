"""Agente ANALISTA DE MERCADO: cuantifica la competencia en Argentina.

Intenta consultar la API de Mercado Libre. Esa API puede exigir token o haber
cambiado: verifica su documentacion actual. Si falla, usa los datos manuales
del CSV (competidores_ar, precio_ar_ars). Si no hay datos, NO inventa nada.
"""
import statistics
import requests
from config import ML_ACCESS_TOKEN

def _consultar_ml(consulta):
    headers = {"Authorization": f"Bearer {ML_ACCESS_TOKEN}"} if ML_ACCESS_TOKEN else {}
    r = requests.get("https://api.mercadolibre.com/sites/MLA/search",
                     params={"q": consulta, "limit": 50}, headers=headers, timeout=15)
    r.raise_for_status()
    data = r.json()
    precios = [x["price"] for x in data.get("results", []) if x.get("price")]
    total = data.get("paging", {}).get("total", len(precios))
    mediana = statistics.median(precios) if precios else None
    return total, mediana

def analizar(p):
    """Devuelve dict con competidores_ar, precio_ar_ars y fuente."""
    try:
        total, mediana = _consultar_ml(p["nombre"])
        return {"competidores_ar": total, "precio_ar_ars": mediana, "fuente": "api_ml"}
    except Exception as e:
        if p.get("competidores_ar") is not None:
            return {"competidores_ar": p["competidores_ar"],
                    "precio_ar_ars": p.get("precio_ar_ars"),
                    "fuente": f"csv (API ML no disponible: {type(e).__name__})"}
        return {"competidores_ar": None, "precio_ar_ars": None, "fuente": "sin_datos"}
