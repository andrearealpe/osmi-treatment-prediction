"""Recursos compartidos de la interfaz, con caché de Streamlit.

Se separa de `modelo.py` para que el back siga sin depender de Streamlit.
"""

from __future__ import annotations

import streamlit as st

from osmi_app import modelo, resultados


@st.cache_resource(show_spinner="Cargando el modelo...")
def modelo_y_referencia():
    """Modelo, su ficha y la referencia de 'persona promedio'. Se carga una vez por servidor."""
    mod = modelo.cargar_modelo()
    ficha = modelo.cargar_ficha()
    referencia = modelo.referencia_de_aportes(mod, resultados.cargar_train())
    return mod, ficha, referencia


@st.cache_data(show_spinner=False)
def tablas_de_resultados():
    """Todas las tablas de la Fase 5 en un dict (son pequeñas y no cambian)."""
    return {
        "metricas": resultados.cargar_metricas(),
        "criterios": resultados.cargar_criterios(),
        "importancia": resultados.cargar_importancia(),
        "confusion": resultados.cargar_confusion(),
        "estabilidad": resultados.cargar_estabilidad(),
        "reducido": resultados.cargar_modelo_reducido(),
    }
