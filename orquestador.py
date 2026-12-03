"""ORQUESTADOR: coordina los agentes. Cada paso se registra en la base de datos."""
import json
import db
from agents import buscador, analista_mercado, analista_costos, redactor

def ejecutar(ruta_csv):
    db.init()
    db.log("Orquestador", "inicio", ruta_csv)
    buscador.cargar_csv(ruta_csv)

    for p in db.listar("nuevo"):
        mercado = analista_mercado.analizar(p)
        db.log("Analista mercado", p["nombre"],
               f"{mercado['competidores_ar']} competidores (fuente: {mercado['fuente']})")
        resultado = analista_costos.evaluar(p, mercado)
        db.actualizar(p["id"], **resultado)
        db.log("Analista costos", p["nombre"], f"{resultado['estado']}: {resultado['motivo']}")

    for p in db.listar("pendiente_contenido"):
        try:
            contenido = redactor.generar(p)
            db.actualizar(p["id"], contenido=json.dumps(contenido, ensure_ascii=False),
                          estado="pendiente_revision")
            db.log("Redactor", p["nombre"], f"contenido listo ({contenido.get('generado_con')})")
        except Exception as e:
            db.log("Redactor", p["nombre"], f"ERROR: {e}")

    pend = len(db.listar("pendiente_revision"))
    db.log("Orquestador", "fin", f"{pend} productos esperan tu aprobacion")
    return pend
