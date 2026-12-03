import sys
import orquestador

ruta = sys.argv[1] if len(sys.argv) > 1 else "data/candidatos_ejemplo.csv"
print(f"Pendientes de revision: {orquestador.ejecutar(ruta)}")
