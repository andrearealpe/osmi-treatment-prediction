"""Lectura de los resultados guardados por los notebooks 04 y 05.

La app nunca recalcula métricas: muestra lo que quedó en data/processed/fase5,
de modo que lo que se ve en pantalla es exactamente lo que está en el informe.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from osmi_app import config

_ARCHIVOS = {
    "metricas": "05_metricas_v1.csv",
    "criterios": "05_criterios_fase1_v1.csv",
    "importancia": "05_importancia_permutacion_v1.csv",
    "confusion": "05_matriz_confusion_test_v1.csv",
    "estabilidad": "05_estabilidad_por_anio_v1.csv",
    "reducido": "05_modelo_reducido_v1.csv",
}


def _leer(clave: str, carpeta: Path = config.FASE5_DIR, **kwargs) -> pd.DataFrame:
    ruta = carpeta / _ARCHIVOS[clave]
    if not ruta.exists():
        raise FileNotFoundError(
            f"Falta {ruta.name}. Se genera ejecutando notebooks/05_evaluacion.ipynb."
        )
    return pd.read_csv(ruta, **kwargs)


def cargar_metricas(carpeta: Path = config.FASE5_DIR) -> pd.DataFrame:
    """Métricas por conjunto (Train, Validation, Test)."""
    return _leer("metricas", carpeta).set_index("conjunto")


def cargar_criterios(carpeta: Path = config.FASE5_DIR) -> pd.DataFrame:
    """Criterios de éxito de la Fase 1 contra el resultado en Test, con su IC 95%."""
    return _leer("criterios", carpeta)


def cargar_importancia(carpeta: Path = config.FASE5_DIR) -> pd.DataFrame:
    df = _leer("importancia", carpeta)
    df.columns = ["variable", "caida_auc", "sd"]
    return df


def cargar_confusion(carpeta: Path = config.FASE5_DIR) -> pd.DataFrame:
    return _leer("confusion", carpeta, index_col=0)


def cargar_estabilidad(carpeta: Path = config.FASE5_DIR) -> pd.DataFrame:
    df = _leer("estabilidad", carpeta)
    df.columns = ["anio", "n", "auc"]
    return df


def cargar_modelo_reducido(carpeta: Path = config.FASE5_DIR) -> pd.DataFrame:
    df = _leer("reducido", carpeta)
    df.columns = ["variables", "auc_cv", "auc_validation"]
    return df


def cargar_train(carpeta: Path = config.FASE3_DIR) -> pd.DataFrame:
    """Train sin transformar, usado solo como referencia de la 'persona promedio'."""
    ruta = carpeta / "03_train_v1.csv"
    if not ruta.exists():
        raise FileNotFoundError(f"Falta {ruta.name}. Se genera con notebooks/03_preparacion_datos.ipynb.")
    df = pd.read_csv(ruta, dtype={"es_independiente": str})
    return df


def intervalo_de(criterios: pd.DataFrame, clave: str) -> str:
    """IC 95% (texto '[bajo, alto]') del criterio cuyo nombre empieza por `clave`."""
    filas = criterios[criterios["criterio"].str.startswith(clave)]
    if filas.empty:
        raise KeyError(f"No hay un criterio que empiece por '{clave}'.")
    return str(filas.iloc[0]["IC 95%"])


_NOMBRES_CRITERIOS = {
    "roc_auc ≥ 0.75": "AUC ≥ 0.75",
    "f1 ≥ 0.7": "F1 ≥ 0.70",
    "recall ≥ 0.75": "Recall ≥ 0.75",
    "precision ≥ 0.65": "Precisión ≥ 0.65",
    "brecha AUC Train-Val ≤ 0.1": "Brecha de AUC entre Train y Validation ≤ 0.10",
    "exactitud > baseline": "Exactitud mayor que el baseline (0.528)",
}


def _si_no(valor) -> str:
    texto = str(valor).strip().lower()
    if texto == "true":
        return "Sí"
    if texto == "false":
        return "No"
    return "—"


def presentar_criterios(criterios: pd.DataFrame) -> pd.DataFrame:
    """Tabla de criterios lista para mostrar: nombres legibles, Sí/No y sin notas dentro de las celdas."""
    tabla = pd.DataFrame(
        {
            "Criterio": criterios["criterio"].map(lambda c: _NOMBRES_CRITERIOS.get(c, c)),
            "Test": criterios["Test"].map(lambda v: f"{float(v):.3f}"),
            "IC 95 %": criterios["IC 95%"].astype(str).str.split("  (", regex=False).str[0].replace("-", "—"),
            "Cumple con el valor": criterios["cumple (valor)"].map(_si_no),
            "Cumple con el límite inferior del IC": criterios["cumple (límite inferior del IC)"].map(_si_no),
        }
    )
    return tabla
