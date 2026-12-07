"""Punto de entrada de la app. Ejecutar con: streamlit run app.py

Define la configuración global, aplica el estilo y arma la navegación lateral.
Cada página vive en pages/ y se comporta como un script independiente.
"""

import streamlit as st

from src import config, estilos

st.set_page_config(
    page_title="OSMI · Búsqueda de tratamiento en tecnología",
    page_icon=":material/psychology:",
    layout="wide",
)
st.markdown(estilos.CSS, unsafe_allow_html=True)
st.logo(str(config.LOGOS_PATH), size="large")

navegacion = st.navigation(
    [
        st.Page("pages/inicio.py", title="Inicio", icon=":material/home:", default=True),
        st.Page("pages/hallazgos.py", title="Hallazgos", icon=":material/insights:"),
        st.Page("pages/prediccion.py", title="Predicción", icon=":material/query_stats:"),
        st.Page("pages/acerca.py", title="Acerca del proyecto", icon=":material/info:"),
    ]
)

with st.sidebar:
    st.caption("Proyecto CRISP-DM · Inteligencia de Datos · Unicauca")
    st.caption("Prototipo exploratorio. No es una herramienta de diagnóstico.")

navegacion.run()
