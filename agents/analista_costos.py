"""Agente ANALISTA DE COSTOS: costo puesto en Argentina, margen y clasificacion."""
from config import (DOLAR, IMPUESTOS_PCT, COMISION_PCT, MARGEN_MINIMO,
                    MARGEN_OBJETIVO_NICHO, UMBRAL_NICHO, UNDERCUT, PALABRAS_REGULADAS)

def costo_puesto_ars(p):
    return (p["precio_usd"] + (p.get("envio_usd") or 0)) * (1 + IMPUESTOS_PCT) * DOLAR

def margen(precio_venta, costo):
    return (precio_venta * (1 - COMISION_PCT) - costo) / precio_venta

def precio_para_margen(costo, m):
    return costo / (1 - COMISION_PCT - m)

def alerta_regulatoria(p):
    texto = f"{p.get('nombre','')} {p.get('categoria','')}".lower()
    hits = [w for w in PALABRAS_REGULADAS if w in texto]
    return ("Revisar regulacion/certificaciones: " + ", ".join(hits)) if hits else ""

def evaluar(p, mercado):
    costo = costo_puesto_ars(p)
    comp, mediana = mercado["competidores_ar"], mercado["precio_ar_ars"]
    base = {"competidores_ar": comp, "precio_ar_ars": mediana,
            "costo_ars": round(costo, 2), "alerta": alerta_regulatoria(p)}

    if comp is None:
        return {**base, "estado": "descartado", "motivo": "Sin datos de mercado AR"}

    if comp <= UMBRAL_NICHO:
        pv = precio_para_margen(costo, MARGEN_OBJETIVO_NICHO)
        tipo = "nicho"
    else:
        if not mediana:
            return {**base, "estado": "descartado", "motivo": "Sin precio de referencia AR"}
        pv = mediana * (1 - UNDERCUT)
        tipo = "competir"

    m = margen(pv, costo)
    if m < MARGEN_MINIMO:
        return {**base, "tipo": tipo, "precio_venta_ars": round(pv, 2), "margen": round(m, 3),
                "estado": "descartado",
                "motivo": f"Margen {m:.0%} menor al minimo {MARGEN_MINIMO:.0%}"}

    return {**base, "tipo": tipo, "precio_venta_ars": round(pv, 2), "margen": round(m, 3),
            "estado": "pendiente_contenido",
            "motivo": f"{tipo}: {comp} competidores, margen {m:.0%}"}
