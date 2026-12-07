"""Pruebas del back: carga, validación de entradas y predicción."""

import math

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline

from osmi_app import config, modelo, resultados

ENTRADA_BASE = {
    "grupo_edad": "25-34",
    "es_independiente": "0",
    "company_size": "6-25",
    "family_history": "Yes",
    "tech_company": "Yes",
    "tech_role": "Yes",
    "mental_health_benefits": "No",
    "employer_mh_importance": 3,
}


@pytest.fixture(scope="module")
def mod():
    return modelo.cargar_modelo()


@pytest.fixture(scope="module")
def train():
    return resultados.cargar_train()


# --- Carga y coherencia con el modelo entrenado -------------------------------
def test_el_modelo_carga_y_es_un_pipeline(mod):
    assert isinstance(mod, Pipeline)


def test_falta_el_modelo_da_un_error_claro(tmp_path):
    with pytest.raises(FileNotFoundError, match="04_modelado"):
        modelo.cargar_modelo(tmp_path / "no_existe.joblib")


def test_campos_coinciden_con_el_modelo(mod):
    """Si se reentrena con otras categorías, config.py debe actualizarse."""
    ohe = mod.named_steps["prep"].named_transformers_["cat"].named_steps["ohe"]
    aprendidas = dict(zip(config.VARIABLES_MODELO[1:], ohe.categories_))
    for campo in config.CAMPOS_CATEGORICOS:
        assert set(campo.opciones) == set(aprendidas[campo.nombre]), campo.nombre


def test_variables_coinciden_con_la_ficha():
    ficha = modelo.cargar_ficha()
    esperadas = set(ficha["variables_numericas"]) | set(ficha["variables_categoricas"])
    assert set(config.VARIABLES_MODELO) == esperadas


def test_aviso_si_cambia_la_version_de_sklearn():
    assert modelo.avisos_de_version({"versiones": {"scikit-learn": "0.0.1"}})
    assert modelo.avisos_de_version(modelo.cargar_ficha()) == []


# --- Validación -----------------------------------------------------------------
def test_entrada_valida_se_normaliza():
    limpia = modelo.validar_entrada(ENTRADA_BASE)
    assert limpia["employer_mh_importance"] == 3.0
    assert set(limpia) == set(config.VARIABLES_MODELO)


def test_falta_una_variable():
    entrada = {k: v for k, v in ENTRADA_BASE.items() if k != "family_history"}
    with pytest.raises(modelo.EntradaInvalida, match="family_history"):
        modelo.validar_entrada(entrada)


def test_variable_desconocida():
    with pytest.raises(modelo.EntradaInvalida, match="genero"):
        modelo.validar_entrada({**ENTRADA_BASE, "genero": "x"})


def test_categoria_no_valida():
    with pytest.raises(modelo.EntradaInvalida, match="family_history"):
        modelo.validar_entrada({**ENTRADA_BASE, "family_history": "Tal vez"})


@pytest.mark.parametrize("valor", [-1, 10.5, "abc", float("nan")])
def test_importancia_fuera_de_rango_o_no_numerica(valor):
    with pytest.raises(modelo.EntradaInvalida):
        modelo.validar_entrada({**ENTRADA_BASE, "employer_mh_importance": valor})


def test_independiente_ignora_la_importancia():
    limpia = modelo.validar_entrada({**ENTRADA_BASE, "es_independiente": "1", "employer_mh_importance": 8})
    assert math.isnan(limpia["employer_mh_importance"])


def test_importancia_vacia_se_acepta():
    assert math.isnan(modelo.validar_entrada({**ENTRADA_BASE, "employer_mh_importance": None})["employer_mh_importance"])


def test_la_fila_conserva_el_orden_de_columnas():
    assert list(modelo.construir_fila(ENTRADA_BASE).columns) == list(config.VARIABLES_MODELO)


# --- Predicción -----------------------------------------------------------------
def test_probabilidad_en_rango_y_determinista(mod):
    a = modelo.predecir(mod, ENTRADA_BASE)
    b = modelo.predecir(mod, ENTRADA_BASE)
    assert 0.0 <= a.probabilidad <= 1.0
    assert a.probabilidad == b.probabilidad


def test_antecedentes_familiares_suben_la_probabilidad(mod):
    con = modelo.predecir(mod, {**ENTRADA_BASE, "family_history": "Yes"}).probabilidad
    sin = modelo.predecir(mod, {**ENTRADA_BASE, "family_history": "No"}).probabilidad
    assert con > sin


def test_funciona_para_una_persona_independiente(mod):
    entrada = {
        **ENTRADA_BASE,
        "es_independiente": "1",
        "company_size": "No aplica",
        "tech_company": "No aplica",
        "tech_role": "No aplica",
        "mental_health_benefits": "No aplica",
        "employer_mh_importance": None,
    }
    assert 0.0 <= modelo.predecir(mod, entrada).probabilidad <= 1.0


def test_todas_las_opciones_son_aceptadas_por_el_modelo(mod):
    """Ninguna categoría del formulario debe romper la predicción."""
    for campo in config.CAMPOS_CATEGORICOS:
        for valor in campo.opciones:
            assert 0.0 <= modelo.predecir(mod, {**ENTRADA_BASE, campo.nombre: valor}).probabilidad <= 1.0


@pytest.mark.parametrize(
    "p, banda",
    [(0.0, "baja"), (0.39, "baja"), (config.BANDA_BAJA, "intermedia"), (0.5, "intermedia"),
     (config.BANDA_ALTA, "intermedia"), (0.61, "alta"), (1.0, "alta")],
)
def test_bandas(p, banda):
    assert modelo.clasificar_banda(p) == banda


def test_los_aportes_reconstruyen_el_logit(mod):
    """intercepto + suma de aportes por variable == logit de la probabilidad."""
    resultado = modelo.predecir(mod, ENTRADA_BASE)
    logit = mod[-1].intercept_[0] + resultado.aportes["aporte"].sum()
    assert logit == pytest.approx(math.log(resultado.probabilidad / (1 - resultado.probabilidad)))


def test_aportes_ordenados_por_magnitud_y_con_referencia(mod, train):
    ref = modelo.referencia_de_aportes(mod, train)
    resultado = modelo.predecir(mod, ENTRADA_BASE, ref)
    absolutos = resultado.aportes["aporte"].abs().tolist()
    assert absolutos == sorted(absolutos, reverse=True)
    assert set(resultado.aportes["variable"]) == set(config.VARIABLES_MODELO)
    assert resultado.aportes.iloc[0]["variable"] == "family_history"


def test_reproduce_el_auc_de_validation(mod):
    """Garantiza que el modelo guardado es el mismo que se evaluó en el informe."""
    val = pd.read_csv(config.FASE3_DIR / "04_validation_v1.csv", dtype={"es_independiente": str})
    auc = roc_auc_score(val["objetivo"], mod.predict_proba(val[list(config.VARIABLES_MODELO)])[:, 1])
    assert auc == pytest.approx(0.754, abs=0.001)


def test_la_tasa_base_coincide_con_los_datos():
    partes = [pd.read_csv(config.FASE3_DIR / f"{n}.csv") for n in ("03_train_v1", "04_validation_v1", "05_test_v1")]
    todo = pd.concat(partes)
    assert len(todo) == 827
    assert todo["objetivo"].mean() == pytest.approx(config.TASA_BASE, abs=0.001)
