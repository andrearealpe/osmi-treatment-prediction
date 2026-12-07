"""Página de hallazgos: métricas y gráficos de la evaluación (Fase 5)."""

import streamlit as st

from osmi_app import config, estilos, graficos, recursos, resultados

st.markdown(
    estilos.cabecera(
        "Hallazgos de la evaluación",
        "Todo lo que se muestra viene de los resultados guardados por el notebook 05",
    ),
    unsafe_allow_html=True,
)

tablas = recursos.tablas_de_resultados()

st.subheader("¿Se cumplieron los criterios de éxito de la Fase 1?")
st.caption(
    "Con el valor medido en Test los 6 criterios se cumplen. Con el límite inferior "
    "del intervalo de confianza solo se sostiene la exactitud, porque Test tiene "
    "apenas 125 filas."
)
criterios = resultados.presentar_criterios(tablas["criterios"])
st.dataframe(criterios, hide_index=True, width="stretch")

st.subheader("Métricas por conjunto")
metricas = tablas["metricas"][["accuracy", "precision", "recall", "f1", "roc_auc"]].rename(
    columns={"accuracy": "Exactitud", "precision": "Precisión", "recall": "Recall", "f1": "F1", "roc_auc": "AUC"}
)
metricas.index.name = "Conjunto"
st.dataframe(metricas.style.format("{:.3f}"), width="stretch")
st.caption(
    "Referencia: un modelo que responde siempre «sí» tendría exactitud 0.528 y AUC 0.5 en Test. "
    "La brecha de AUC entre Train y Validation es 0.039."
)

st.divider()
st.subheader("Gráficos")

mostrar_importancia = st.checkbox("Importancia de cada variable", value=True)
if mostrar_importancia:
    izq, der = st.columns([3, 2])
    izq.pyplot(graficos.importancia(tablas["importancia"]), width="stretch")
    der.markdown(
        estilos.tarjeta(
            "Cómo leerlo",
            "<p>Mide cuánto cae el AUC cuando se desordena una variable. "
            "<b>Antecedentes familiares</b> pesa mucho más que las demás; "
            "<b>beneficios de salud mental</b> es la segunda. Las barras de las "
            "demás variables son indistinguibles de cero.</p>",
        ),
        unsafe_allow_html=True,
    )

mostrar_confusion = st.checkbox("Matriz de confusión y curva ROC", value=True)
if mostrar_confusion:
    izq, der = st.columns(2)
    izq.pyplot(graficos.matriz_confusion(tablas["confusion"]), width="stretch")
    ruta_roc = config.FIGURAS_DIR / "05_curva_roc.png"
    if ruta_roc.exists():
        der.image(str(ruta_roc), caption="Curva ROC en Test", width="stretch")
    conf = tablas["confusion"].to_numpy()
    tn, fp, fn, tp = conf[0, 0], conf[0, 1], conf[1, 0], conf[1, 1]
    st.caption(
        f"En Test, de {tp + fn} personas que sí buscaron tratamiento el modelo acierta {tp} "
        f"(recall {tp / (tp + fn):.3f}) y se le escapan {fn}. De {tn + fp} que no buscaron, "
        f"marca como «sí» a {fp}."
    )

mostrar_estabilidad = st.checkbox("Estabilidad por año", value=False)
if mostrar_estabilidad:
    izq, der = st.columns([3, 2])
    izq.pyplot(graficos.estabilidad(tablas["estabilidad"]), width="stretch")
    der.markdown(
        estilos.tarjeta(
            "Cómo leerlo",
            "<p>Se entrena sin un año y se evalúa en ese año. El AUC se mantiene "
            "entre 0.70 y 0.83; <b>2022</b> queda por debajo del umbral de 0.75.</p>",
        ),
        unsafe_allow_html=True,
    )

mostrar_reducido = st.checkbox("Modelo reducido (análisis de respaldo)", value=False)
if mostrar_reducido:
    izq, der = st.columns([3, 2])
    izq.pyplot(graficos.modelo_reducido(tablas["reducido"]), width="stretch")
    der.markdown(
        estilos.tarjeta(
            "Cómo leerlo",
            "<p>Con solo <b>antecedentes familiares y beneficios</b> el modelo rinde "
            "prácticamente igual que con las 8 variables. Sin antecedentes familiares "
            "el AUC cae a 0.64.</p>",
        ),
        unsafe_allow_html=True,
    )
