import json
import pandas as pd
import streamlit as st
import config
import db
import orquestador
from agents import publicador

st.set_page_config(page_title="Tienda de agentes", layout="wide")
db.init()
st.title("Panel de agentes: ofertas, contenido y publicacion")

# ---------- Barra lateral: parametros y ejecucion ----------
with st.sidebar:
    st.header("Parametros (editalos en .env)")
    st.write(f"Dolar: {config.DOLAR:,.0f} ARS")
    st.write(f"Impuestos: {config.IMPUESTOS_PCT:.0%}")
    st.write(f"Comision plataforma: {config.COMISION_PCT:.0%}")
    st.write(f"Margen minimo: {config.MARGEN_MINIMO:.0%}")
    st.write(f"Nicho si competidores <= {config.UMBRAL_NICHO}")
    st.caption("Claude: " + ("activado" if config.ANTHROPIC_API_KEY else "sin API key (plantillas)"))
    st.divider()
    archivo = st.file_uploader("CSV de candidatos", type="csv")
    if st.button("Ejecutar agentes", type="primary"):
        ruta = "data/candidatos_ejemplo.csv"
        if archivo is not None:
            ruta = "data/subido.csv"
            with open(ruta, "wb") as f:
                f.write(archivo.getbuffer())
        with st.spinner("Los agentes estan trabajando..."):
            try:
                pend = orquestador.ejecutar(ruta)
                st.success(f"Listo: {pend} productos esperan tu revision")
            except Exception as e:
                st.error(f"Error: {e}")

tab_act, tab_prod, tab_rev, tab_pub = st.tabs(
    ["Actividad en vivo", "Productos", "Revision", "Publicacion"])

# ---------- Actividad ----------
with tab_act:
    st.button("Actualizar")
    logs = db.ultimos_logs(200)
    if logs:
        st.dataframe(pd.DataFrame(logs), width="stretch", hide_index=True)
    else:
        st.info("Todavia no hay actividad. Ejecuta los agentes desde la barra lateral.")

# ---------- Productos ----------
with tab_prod:
    productos = db.listar()
    if productos:
        df = pd.DataFrame(productos)[["id", "nombre", "tipo", "competidores_ar", "costo_ars",
                                      "precio_venta_ars", "margen", "estado", "motivo", "alerta"]]
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("Sin productos todavia.")

# ---------- Revision (humano en el circuito) ----------
with tab_rev:
    pendientes = db.listar("pendiente_revision")
    if not pendientes:
        st.info("No hay productos pendientes de revision.")
    for p in pendientes:
        c = json.loads(p["contenido"] or "{}")
        with st.expander(f"{p['nombre']}  |  {p['tipo']}  |  margen {p['margen']:.0%}"):
            col1, col2, col3 = st.columns(3)
            col1.metric("Costo puesto", f"${p['costo_ars']:,.0f}")
            col2.metric("Precio de venta", f"${p['precio_venta_ars']:,.0f}")
            col3.metric("Competidores AR", p["competidores_ar"])
            if p["alerta"]:
                st.warning(p["alerta"])
            if p["tipo"] == "nicho":
                st.info("Nicho: valida que exista demanda real, no solo falta de oferta.")
            titulo = st.text_input("Titulo", c.get("titulo", ""), key=f"t{p['id']}")
            desc = st.text_area("Descripcion", c.get("descripcion", ""), key=f"d{p['id']}")
            st.write("Posteos sugeridos:")
            for post in c.get("posteos", []):
                st.write(f"- {post}")
            a, b = st.columns(2)
            if a.button("Aprobar", key=f"ok{p['id']}"):
                c["titulo"], c["descripcion"] = titulo, desc
                db.actualizar(p["id"], estado="aprobado",
                              contenido=json.dumps(c, ensure_ascii=False))
                db.log("Humano", "aprobo", p["nombre"])
                st.rerun()
            if b.button("Rechazar", key=f"no{p['id']}"):
                db.actualizar(p["id"], estado="rechazado")
                db.log("Humano", "rechazo", p["nombre"])
                st.rerun()

# ---------- Publicacion ----------
with tab_pub:
    aprobados = db.listar("aprobado")
    st.write(f"Aprobados listos para exportar: {len(aprobados)}")
    if aprobados and st.button("Exportar CSV de publicaciones"):
        ruta = publicador.exportar_aprobados()
        st.success(f"Exportado en {ruta}")
    st.caption("El CSV se carga en Mercado Libre / Tienda Nube. "
               "La publicacion por API es el siguiente paso (agents/publicador.py).")
