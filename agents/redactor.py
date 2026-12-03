"""Agente REDACTOR: ficha de producto y posteos con Claude (o plantilla si no hay API key)."""
import json
import anthropic
from config import ANTHROPIC_API_KEY, MODEL

SISTEMA = (
    "Eres redactor de e-commerce argentino. Escribis en espanol rioplatense, claro y honesto. "
    "Usa SOLO los datos que te doy: NO inventes especificaciones, medidas, materiales, "
    "garantias ni afirmaciones de salud. Si falta un dato, no lo menciones. "
    "Responde UNICAMENTE un JSON con las claves: titulo (max 60 caracteres), "
    "descripcion (3-5 lineas), posteos (lista de 3 textos cortos para redes)."
)

def _plantilla(p):
    return {
        "titulo": p["nombre"][:60],
        "descripcion": f"{p['nombre']}. Categoria: {p.get('categoria') or 'general'}. "
                       "Completar con especificaciones reales antes de publicar.",
        "posteos": [f"Llego: {p['nombre']}. Consultanos!"] * 3,
        "generado_con": "plantilla (sin ANTHROPIC_API_KEY)",
    }

def generar(p):
    if not ANTHROPIC_API_KEY:
        return _plantilla(p)
    cliente = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    datos = {"nombre": p["nombre"], "categoria": p.get("categoria"),
             "tipo": p.get("tipo"), "precio_venta_ars": p.get("precio_venta_ars")}
    r = cliente.messages.create(
        model=MODEL, max_tokens=1200, system=SISTEMA,
        messages=[{"role": "user", "content": json.dumps(datos, ensure_ascii=False)}])
    texto = r.content[0].text
    try:
        data = json.loads(texto[texto.index("{"): texto.rindex("}") + 1])
        data["generado_con"] = MODEL
        return data
    except (ValueError, json.JSONDecodeError):
        return _plantilla(p)
