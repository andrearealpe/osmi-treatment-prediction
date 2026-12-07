"""Back de la app: carga del modelo, validación de entradas y predicción.

Este módulo no importa Streamlit a propósito: así se puede probar con pytest
sin levantar la interfaz y reutilizar desde un notebook.
"""

from __future__ import annotations

import json
import math
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import joblib
import numpy as np
import pandas as pd
import sklearn

from osmi_app import config


class EntradaInvalida(ValueError):
    """La combinación de respuestas no se puede enviar al modelo."""


@dataclass(frozen=True)
class Resultado:
    """Salida de una predicción."""

    probabilidad: float
    banda: str  # "baja" | "intermedia" | "alta"
    aportes: pd.DataFrame  # columnas: variable, aporte (en log-odds, vs. el promedio de Train)


# --- Carga ---------------------------------------------------------------------
def cargar_modelo(ruta: Path = config.MODELO_PATH):
    """Carga el Pipeline completo (preprocesamiento + regresión logística)."""
    if not Path(ruta).exists():
        raise FileNotFoundError(
            f"No se encontró el modelo en {ruta}. Se genera ejecutando "
            "notebooks/04_modelado.ipynb."
        )
    return joblib.load(ruta)


def cargar_ficha(ruta: Path = config.FICHA_PATH) -> dict[str, Any]:
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def avisos_de_version(ficha: Mapping[str, Any]) -> list[str]:
    """Compara la versión de scikit-learn actual con la del entrenamiento.

    Un modelo serializado con joblib puede fallar o comportarse distinto si la
    versión cambia, por eso se avisa en lugar de asumir que todo está bien.
    """
    esperada = ficha.get("versiones", {}).get("scikit-learn")
    if esperada and esperada != sklearn.__version__:
        return [
            f"El modelo se entrenó con scikit-learn {esperada} y esta app usa "
            f"{sklearn.__version__}. Los resultados podrían diferir."
        ]
    return []


# --- Validación ----------------------------------------------------------------
def validar_entrada(entrada: Mapping[str, Any]) -> dict[str, Any]:
    """Valida y normaliza las respuestas. Devuelve un dict listo para el modelo.

    Reglas:
    - Deben venir exactamente las 8 variables del modelo.
    - Cada categórica debe ser una de las categorías con las que se entrenó.
    - La importancia (0-10) puede faltar; si la persona es independiente se
      ignora (en los datos esa variable está vacía para quienes trabajan por
      cuenta propia).
    """
    faltantes = [v for v in config.VARIABLES_MODELO if v not in entrada]
    sobrantes = [v for v in entrada if v not in config.VARIABLES_MODELO]
    if faltantes or sobrantes:
        raise EntradaInvalida(
            f"Variables faltantes: {faltantes or 'ninguna'}; "
            f"no reconocidas: {sobrantes or 'ninguna'}."
        )

    limpia: dict[str, Any] = {}
    for campo in config.CAMPOS_CATEGORICOS:
        valor = entrada[campo.nombre]
        if valor not in campo.opciones:
            raise EntradaInvalida(
                f"Valor no válido para '{campo.nombre}': {valor!r}. "
                f"Opciones: {list(campo.opciones)}."
            )
        limpia[campo.nombre] = valor

    importancia = entrada[config.CAMPO_NUMERICO]
    if limpia["es_independiente"] == "1" or importancia is None:
        limpia[config.CAMPO_NUMERICO] = np.nan
    else:
        try:
            importancia = float(importancia)
        except (TypeError, ValueError) as exc:
            raise EntradaInvalida(f"La importancia debe ser un número, no {importancia!r}.") from exc
        minimo, maximo = config.RANGO_NUMERICO
        if math.isnan(importancia) or not (minimo <= importancia <= maximo):
            raise EntradaInvalida(f"La importancia debe estar entre {minimo:g} y {maximo:g}.")
        limpia[config.CAMPO_NUMERICO] = importancia
    return limpia


def construir_fila(entrada: Mapping[str, Any]) -> pd.DataFrame:
    """Una fila con las columnas en el orden en que se entrenó el modelo."""
    limpia = validar_entrada(entrada)
    return pd.DataFrame([limpia], columns=list(config.VARIABLES_MODELO))


# --- Predicción ----------------------------------------------------------------
def clasificar_banda(probabilidad: float) -> str:
    if probabilidad < config.BANDA_BAJA:
        return "baja"
    if probabilidad > config.BANDA_ALTA:
        return "alta"
    return "intermedia"


def _variable_de(nombre_columna: str) -> str:
    """'cat__family_history_Yes' -> 'family_history'; 'num__x' -> 'x'."""
    resto = nombre_columna.split("__", 1)[1]
    for variable in sorted(config.VARIABLES_MODELO, key=len, reverse=True):
        if resto == variable or resto.startswith(variable + "_"):
            return variable
    raise KeyError(f"Columna transformada sin variable asociada: {nombre_columna}")


def _contribuciones(modelo, filas: pd.DataFrame) -> pd.DataFrame:
    """Aporte de cada variable original al log-odds (coeficiente x valor transformado)."""
    transformado = modelo[:-1].transform(filas)
    if hasattr(transformado, "toarray"):
        transformado = transformado.toarray()
    coef = modelo[-1].coef_[0]
    columnas = modelo[:-1].get_feature_names_out()
    por_columna = pd.DataFrame(np.asarray(transformado) * coef, columns=columnas)
    variables = [_variable_de(c) for c in columnas]
    return por_columna.T.groupby(variables).sum().T


def referencia_de_aportes(modelo, train: pd.DataFrame) -> pd.Series:
    """Aporte promedio de cada variable en Train: la 'persona promedio' de referencia."""
    return _contribuciones(modelo, train[list(config.VARIABLES_MODELO)]).mean()


def predecir(modelo, entrada: Mapping[str, Any], referencia: pd.Series | None = None) -> Resultado:
    """Probabilidad estimada y qué variables empujan el resultado hacia arriba o abajo."""
    fila = construir_fila(entrada)
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # un aviso de sklearn aquí sería un problema real
        probabilidad = float(modelo.predict_proba(fila)[0, 1])
    aportes = _contribuciones(modelo, fila).iloc[0]
    if referencia is not None:
        aportes = aportes - referencia
    tabla = (
        aportes.rename("aporte")
        .rename_axis("variable")
        .reset_index()
        .sort_values("aporte", key=np.abs, ascending=False, ignore_index=True)
    )
    return Resultado(probabilidad, clasificar_banda(probabilidad), tabla)
