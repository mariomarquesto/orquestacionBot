import os
from dotenv import load_dotenv

load_dotenv()

def _f(nombre, defecto):
    return float(os.getenv(nombre, defecto))

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
DB_PATH = os.getenv("DB_PATH", "data/tienda.db")
ML_ACCESS_TOKEN = os.getenv("ML_ACCESS_TOKEN", "")

# --- Parametros economicos: AJUSTALOS a valores reales y vigentes ---
DOLAR = _f("DOLAR_ARS", 1200)
IMPUESTOS_PCT = _f("IMPUESTOS_PCT", 0.50)          # impuestos de importacion sobre compra+envio
COMISION_PCT = _f("COMISION_PLATAFORMA_PCT", 0.15)  # comision + costo financiero sobre precio de venta
MARGEN_MINIMO = _f("MARGEN_MINIMO", 0.30)
MARGEN_OBJETIVO_NICHO = _f("MARGEN_OBJETIVO_NICHO", 0.45)
UMBRAL_NICHO = int(_f("UMBRAL_NICHO", 3))           # <= este numero de competidores = nicho
MAX_PRODUCTOS = int(_f("MAX_PRODUCTOS", 50))        # limite por corrida
UNDERCUT = 0.03                                     # competir: 3% por debajo de la mediana

# Categorias que suelen requerir certificaciones/permisos: se marcan para revision manual
PALABRAS_REGULADAS = [
    "suplemento", "cosmetic", "crema", "juguete", "bateria", "vape", "medicin",
    "electronic", "cargador", "bluetooth", "alimento", "bebe", "dron",
]
