"""Pruebas de la interfaz con el framework de pruebas de Streamlit (sin navegador)."""

import pytest
from streamlit.testing.v1 import AppTest

from osmi_app import config

TIEMPO = 60


def _correr(archivo: str) -> AppTest:
    at = AppTest.from_file(str(config.RAIZ / archivo), default_timeout=TIEMPO)
    at.run()
    return at


@pytest.mark.parametrize("pagina", ["vistas/inicio.py", "vistas/hallazgos.py", "vistas/prediccion.py", "vistas/acerca.py"])
def test_las_paginas_cargan_sin_errores(pagina):
    at = _correr(pagina)
    assert not at.exception, [e.value for e in at.exception]


def test_app_principal_carga():
    at = _correr("app.py")
    assert not at.exception, [e.value for e in at.exception]


def test_estimar_muestra_un_porcentaje():
    at = _correr("vistas/prediccion.py")
    at.button[0].click().run()
    assert not at.exception
    assert any("osmi-resultado" in m.value for m in at.markdown)


def test_cambiar_una_respuesta_pide_volver_a_estimar():
    at = _correr("vistas/prediccion.py")
    at.button[0].click().run()
    at.selectbox(key="in_family_history").set_value("No").run()
    assert any("Vuelve a pulsar" in i.value for i in at.info)
    assert not any("osmi-resultado" in m.value for m in at.markdown)


def test_independiente_desactiva_la_importancia_y_predice():
    at = _correr("vistas/prediccion.py")
    at.selectbox(key="in_es_independiente").set_value("1").run()
    assert at.slider(key="in_importancia").disabled
    at.button[0].click().run()
    assert not at.exception
    assert any("osmi-resultado" in m.value for m in at.markdown)


def test_lanzador_de_compatibilidad_arranca_la_app_completa():
    """Streamlit Cloud puede quedar con pages/acerca.py como archivo principal."""
    at = _correr("pages/acerca.py")
    assert not at.exception, [e.value for e in at.exception]
    assert any("Acerca" in str(m.value) or "OSMI" in str(m.value) for m in at.markdown)
