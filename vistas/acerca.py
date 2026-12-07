"""Página informativa: datos, método, límites y equipo."""

import streamlit as st

from osmi_app import config, estilos, recursos

st.markdown(
    estilos.cabecera(
        "Acerca del proyecto",
        "Datos, método y límites del modelo",
    ),
    unsafe_allow_html=True,
)

_, ficha, _ = recursos.modelo_y_referencia()

izq, der = st.columns(2)
izq.markdown(
    estilos.tarjeta(
        "Datos",
        "<p>Encuesta de OSMI (Open Sourcing Mental Illness) sobre salud mental en el "
        "sector tecnológico, ediciones 2019 a 2022: 827 respuestas. El objetivo es si "
        "la persona buscó tratamiento profesional (" + f"{config.TASA_BASE:.0%}" + " respondió que sí).</p>"
        "<p>Se excluyeron género, raza y país, y las variables clínicas o de entorno "
        "laboral que podían filtrar la respuesta.</p>",
    ),
    unsafe_allow_html=True,
)
der.markdown(
    estilos.tarjeta(
        "Método (CRISP-DM)",
        "<ul><li>Partición 70/15/15 estratificada: 578 / 124 / 125 filas.</li>"
        "<li>Cinco modelos comparados con validación cruzada de 5 folds.</li>"
        "<li>Modelo final: regresión logística L2 (C = 0.03), elegida por simplicidad "
        "entre los de rendimiento similar.</li>"
        "<li>Test se usó una sola vez, en la evaluación final.</li></ul>",
    ),
    unsafe_allow_html=True,
)

izq, der = st.columns(2)
izq.markdown(
    estilos.tarjeta(
        "Límites",
        "<ul><li>Con 125 filas en Test, los intervalos de confianza son amplios.</li>"
        "<li>Es una asociación estadística, no una causa.</li>"
        "<li>Una sola variable concentra casi todo el poder predictivo.</li>"
        "<li>El AUC por año baja a 0.70 en 2022.</li>"
        "<li>No se recomienda un uso operativo sobre personas individuales.</li></ul>",
        roja=True,
    ),
    unsafe_allow_html=True,
)
der.markdown(
    estilos.tarjeta(
        "Equipo",
        "<p>Thalía Bernal Epe, Manuela Meneses Erazo y Andrea Realpe Muñoz.<br>"
        "Ingeniería de Sistemas, Universidad del Cauca.<br>"
        "Docente: Néstor Díaz.</p>",
    ),
    unsafe_allow_html=True,
)

with st.expander("Ficha técnica del modelo"):
    st.json(ficha)
