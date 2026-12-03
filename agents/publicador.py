"""Agente PUBLICADOR: solo actua sobre productos APROBADOS por una persona.

Modo por defecto: exporta un CSV listo para cargar en Mercado Libre / Tienda Nube.
Publicar por API requiere OAuth, categoria, atributos e imagenes de cada
plataforma: queda como siguiente paso (ver publicar_api).
"""
import json
import os
import time
import pandas as pd
import db

def exportar_aprobados():
    aprobados = db.listar("aprobado")
    if not aprobados:
        return None
    filas = []
    for p in aprobados:
        c = json.loads(p["contenido"] or "{}")
        filas.append({"titulo": c.get("titulo", p["nombre"]),
                      "descripcion": c.get("descripcion", ""),
                      "precio_ars": round(p["precio_venta_ars"]),
                      "categoria": p["categoria"], "url_origen": p["url"],
                      "posteos": " | ".join(c.get("posteos", []))})
        db.actualizar(p["id"], estado="publicado")
    os.makedirs("data/export", exist_ok=True)
    ruta = f"data/export/publicaciones_{time.strftime('%Y%m%d_%H%M%S')}.csv"
    pd.DataFrame(filas).to_csv(ruta, index=False, encoding="utf-8-sig")
    db.log("Publicador", "exporto", f"{len(filas)} publicaciones -> {ruta}")
    return ruta

def publicar_api(producto):
    raise NotImplementedError(
        "Integra aqui la API oficial de tu plataforma (OAuth, categoria, atributos, imagenes).")
