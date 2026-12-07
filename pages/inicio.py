"""Página de inicio: qué es el proyecto, resultados clave y alcance."""

import streamlit as st

from osmi_app import estilos, recursos, resultados

st.markdown(
    estilos.cabecera(
        "Búsqueda de tratamiento en salud mental en tecnología",
        "Modelo exploratorio sobre la encuesta OSMI 2019-2022 · 827 respuestas",
        con_logos=True,
    ),
    unsafe_allow_html=True,
)

tablas = recursos.tablas_de_resultados()
test = tablas["metricas"].loc["Test"]
ic = lambda clave: resultados.intervalo_de(tablas["criterios"], clave)  # noqa: E731

st.subheader("Resultado en el conjunto de prueba (Test)")
columnas = st.columns(4)
tarjetas = [
    ("AUC", f"{test['roc_auc']:.3f}", f"IC 95 % {ic('roc_auc')}"),
    ("F1", f"{test['f1']:.3f}", f"IC 95 % {ic('f1')}"),
    ("Recall", f"{test['recall']:.3f}", f"IC 95 % {ic('recall')}"),
    ("Precisión", f"{test['precision']:.3f}", f"IC 95 % {ic('precision')}"),
]
for col, (nombre, valor, detalle) in zip(columnas, tarjetas):
    col.markdown(estilos.metrica(nombre, valor, detalle), unsafe_allow_html=True)

st.write("")
izq, centro, der = st.columns(3)
izq.markdown(
    estilos.tarjeta(
        "Qué hace",
        "<p>Estima la probabilidad de que una persona del sector tecnológico haya "
        "buscado tratamiento profesional, a partir de 8 respuestas sobre su perfil "
        "y su entorno laboral.</p>",
    ),
    unsafe_allow_html=True,
)
centro.markdown(
    estilos.tarjeta(
        "Qué encontró",
        "<ul><li>Los antecedentes familiares son el factor dominante.</li>"
        "<li>Los beneficios de salud mental del empleador aportan una señal menor.</li>"
        "<li>Las otras 6 variables casi no cambian el resultado.</li></ul>",
    ),
    unsafe_allow_html=True,
)
der.markdown(
    estilos.tarjeta(
        "Cómo se usa",
        "<p>En <b>Predicción</b> se llena el formulario y se obtiene una probabilidad "
        "con las variables que más pesaron. En <b>Hallazgos</b> se ven las métricas "
        "y los gráficos de la evaluación.</p>",
    ),
    unsafe_allow_html=True,
)

st.markdown(
    estilos.aviso(
        "Alcance: este prototipo es exploratorio y sirve para entender patrones en "
        "grupos. No diagnostica, no sustituye a una persona profesional de la salud "
        "y no debe usarse para decidir sobre una persona (por ejemplo, en procesos "
        "de selección). Si necesitas apoyo, busca ayuda profesional."
    ),
    unsafe_allow_html=True,
)
