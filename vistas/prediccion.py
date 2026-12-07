"""Página de predicción: formulario con las 8 variables y resultado interpretado."""

import streamlit as st

from osmi_app import config, estilos, graficos, modelo, recursos

st.markdown(
    estilos.cabecera(
        "Estimar una probabilidad",
        "Responde las 8 preguntas del modelo final (regresión logística)",
    ),
    unsafe_allow_html=True,
)

mod, ficha, referencia = recursos.modelo_y_referencia()
for texto in modelo.avisos_de_version(ficha):
    st.warning(texto)

st.markdown(
    estilos.nota(
        "Las respuestas se usan solo para calcular el resultado en esta sesión: no se "
        "guardan ni se envían a ningún lado. El resultado es una estimación estadística "
        "de grupo, no un diagnóstico."
    ),
    unsafe_allow_html=True,
)


def _selector(campo: config.Campo, columna):
    return columna.selectbox(
        campo.etiqueta,
        options=list(campo.opciones),
        format_func=campo.opciones.get,
        help=campo.ayuda,
        key=f"in_{campo.nombre}",
    )


campos = {c.nombre: c for c in config.CAMPOS_CATEGORICOS}
izq, der = st.columns(2)
entrada = {}
entrada["grupo_edad"] = _selector(campos["grupo_edad"], izq)
entrada["es_independiente"] = _selector(campos["es_independiente"], der)
es_independiente = entrada["es_independiente"] == "1"

entrada["company_size"] = _selector(campos["company_size"], izq)
entrada["family_history"] = _selector(campos["family_history"], der)
entrada["tech_company"] = _selector(campos["tech_company"], izq)
entrada["tech_role"] = _selector(campos["tech_role"], der)
entrada["mental_health_benefits"] = _selector(campos["mental_health_benefits"], izq)

minimo, maximo = config.RANGO_NUMERICO
importancia = der.slider(
    config.ETIQUETA_NUMERICA,
    min_value=minimo,
    max_value=maximo,
    value=5.0,
    step=1.0,
    disabled=es_independiente,
    help="Se desactiva si trabajas por cuenta propia: en los datos esa pregunta queda vacía.",
    key="in_importancia",
)
entrada[config.CAMPO_NUMERICO] = None if es_independiente else importancia

if es_independiente:
    st.info(
        "Si eres independiente, lo habitual es responder «No aplica» en tamaño de "
        "empresa y en beneficios del empleador."
    )

if st.button("Estimar probabilidad", type="primary"):
    try:
        st.session_state["resultado"] = (
            dict(entrada),
            modelo.predecir(mod, entrada, referencia),
        )
    except modelo.EntradaInvalida as error:
        st.session_state.pop("resultado", None)
        st.error(str(error))

guardado = st.session_state.get("resultado")
if guardado:
    entrada_guardada, resultado = guardado
    if entrada_guardada != entrada:
        st.info("Cambiaste las respuestas. Vuelve a pulsar «Estimar probabilidad» para actualizar.")
    else:
        st.markdown(estilos.resultado(resultado.probabilidad, resultado.banda), unsafe_allow_html=True)
        st.caption(
            f"Para comparar: en los datos, {config.TASA_BASE:.0%} de las personas dijo haber buscado tratamiento. "
            "Las bandas (baja, intermedia, alta) son descriptivas, no un punto de corte validado."
        )
        with st.expander("¿Qué pesó en esta estimación?", expanded=True):
            st.pyplot(graficos.aportes(resultado.aportes), width="stretch")
            st.caption(
                "Cada barra compara tus respuestas con la persona promedio de los datos de "
                "entrenamiento. Hacia la derecha (azul oscuro) sube la probabilidad; hacia la izquierda (azul claro) baja."
            )
