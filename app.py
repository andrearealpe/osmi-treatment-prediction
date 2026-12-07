"""Punto de entrada de la app. Ejecutar con: streamlit run app.py

Define la configuración global, aplica el estilo y arma la navegación lateral.
Cada página vive en vistas/ y se comporta como un script independiente.
"""

import sys
from pathlib import Path

import streamlit as st

# Garantiza que la carpeta del proyecto esté en el path, también en Streamlit Cloud.
RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from osmi_app import config, estilos

st.set_page_config(
    page_title="OSMI · Búsqueda de tratamiento en tecnología",
    page_icon=":material/psychology:",
    layout="wide",
)
st.markdown(estilos.CSS, unsafe_allow_html=True)
st.logo(str(config.LOGOS_PATH), size="large")

navegacion = st.navigation(
    [
        st.Page(str(RAIZ / "vistas" / "inicio.py"), title="Inicio", icon=":material/home:", default=True),
        st.Page(str(RAIZ / "vistas" / "hallazgos.py"), title="Hallazgos", icon=":material/insights:"),
        st.Page(str(RAIZ / "vistas" / "prediccion.py"), title="Predicción", icon=":material/query_stats:"),
        st.Page(str(RAIZ / "vistas" / "acerca.py"), title="Acerca del proyecto", icon=":material/info:"),
    ]
)

with st.sidebar:
    st.caption("Proyecto CRISP-DM · Inteligencia de Datos · Unicauca")
    st.caption("Prototipo exploratorio. No es una herramienta de diagnóstico.")

navegacion.run()
