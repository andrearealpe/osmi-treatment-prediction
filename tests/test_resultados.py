"""Pruebas de la lectura de resultados guardados."""

import pytest

from osmi_app import config, graficos, resultados


def test_metricas_de_test_coinciden_con_el_informe():
    test = resultados.cargar_metricas().loc["Test"]
    assert test["roc_auc"] == pytest.approx(0.799, abs=0.001)
    assert test["f1"] == pytest.approx(0.771, abs=0.001)
    assert test["recall"] == pytest.approx(0.818, abs=0.001)


def test_matriz_de_confusion_suma_el_tamano_de_test():
    assert resultados.cargar_confusion().to_numpy().sum() == 125


def test_estabilidad_tiene_los_cuatro_anios():
    assert resultados.cargar_estabilidad()["anio"].tolist() == [2019, 2020, 2021, 2022]


def test_importancia_la_mayor_es_antecedentes_familiares():
    df = resultados.cargar_importancia()
    assert df.sort_values("caida_auc").iloc[-1]["variable"] == "family_history"


def test_intervalo_de_un_criterio():
    assert resultados.intervalo_de(resultados.cargar_criterios(), "roc_auc") == "[0.72, 0.88]"


def test_intervalo_de_criterio_inexistente():
    with pytest.raises(KeyError):
        resultados.intervalo_de(resultados.cargar_criterios(), "kappa")


def test_archivo_faltante_indica_que_notebook_lo_genera(tmp_path):
    with pytest.raises(FileNotFoundError, match="05_evaluacion"):
        resultados.cargar_metricas(tmp_path)


def test_las_figuras_se_construyen():
    assert graficos.importancia(resultados.cargar_importancia()).axes
    assert graficos.estabilidad(resultados.cargar_estabilidad()).axes
    assert graficos.matriz_confusion(resultados.cargar_confusion()).axes
    assert graficos.modelo_reducido(resultados.cargar_modelo_reducido()).axes


def test_existen_las_figuras_estaticas():
    assert (config.FIGURAS_DIR / "05_curva_roc.png").exists()


def test_tabla_de_criterios_legible():
    tabla = resultados.presentar_criterios(resultados.cargar_criterios())
    assert len(tabla) == 6
    assert set(tabla["Cumple con el valor"]) == {"Sí"}
    assert tabla["Cumple con el límite inferior del IC"].tolist() == ["No", "No", "No", "No", "—", "Sí"]
    assert "baseline" not in tabla["IC 95 %"].iloc[-1]
    assert not tabla["Criterio"].str.contains("roc_auc|precision ").any()
