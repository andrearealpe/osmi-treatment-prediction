"""Pruebas de las plantillas HTML."""

from osmi_app import config, estilos


def test_los_logos_existen():
    assert config.LOGOS_PATH.exists()
    assert config.LOGOS_BLANCO_PATH.exists()


def test_cabecera_escapa_el_texto():
    html = estilos.cabecera("<script>x</script>", "a & b")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html and "a &amp; b" in html


def test_cabecera_con_logos_incrusta_la_imagen():
    assert "data:image/png;base64," in estilos.cabecera("t", "s", con_logos=True)
    assert "<img" not in estilos.cabecera("t", "s")


def test_resultado_usa_el_porcentaje_redondeado():
    assert "73 %" in estilos.resultado(0.734, "alta")


def test_el_resultado_nunca_usa_rojo():
    """Una probabilidad alta no es una alarma: el rojo se reserva para advertencias."""
    for banda in ("baja", "intermedia", "alta"):
        assert config.ROJO.lower() not in estilos.resultado(0.8, banda).lower()


def test_la_nota_neutra_no_usa_el_estilo_de_advertencia():
    html = estilos.nota("Las respuestas no se guardan")
    assert "osmi-nota" in html and "osmi-aviso" not in html
