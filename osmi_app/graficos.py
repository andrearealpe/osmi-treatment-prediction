"""Figuras de la página Hallazgos, con la paleta azul y rojo del proyecto.

Cada función recibe un DataFrame (ver osmi_app/resultados.py) y devuelve una
`matplotlib.figure.Figure`; la página decide dónde dibujarla. No se usa pyplot
global para no compartir estado entre sesiones de usuarios.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure

from osmi_app import config

_FUENTE = {"family": "DejaVu Sans", "size": 10}


def _figura(ancho: float = 6.4, alto: float = 3.6):
    fig = Figure(figsize=(ancho, alto), dpi=150, facecolor="white")
    ax = fig.subplots()
    ax.set_facecolor("white")
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(config.GRIS)
    ax.tick_params(colors=config.TINTA, labelsize=_FUENTE["size"])
    return fig, ax


def importancia(df: pd.DataFrame) -> Figure:
    """Caída de AUC al permutar cada variable (barras horizontales)."""
    datos = df.sort_values("caida_auc")
    fig, ax = _figura(6.4, 3.8)
    colores = [config.AZUL if v == datos["caida_auc"].max() else config.AZUL_SUAVE for v in datos["caida_auc"]]
    etiquetas = [config.NOMBRES_LEGIBLES.get(v, v) for v in datos["variable"]]
    ax.barh(etiquetas, datos["caida_auc"], xerr=datos["sd"], color=colores, ecolor=config.GRIS, capsize=2)
    ax.axvline(0, color=config.GRIS, linewidth=0.8)
    ax.set_xlabel("Caída de AUC al permutar la variable", color=config.TINTA)
    fig.tight_layout()
    return fig


def estabilidad(df: pd.DataFrame, umbral: float = 0.75) -> Figure:
    """AUC al dejar un año fuera, contra el umbral de la Fase 1."""
    fig, ax = _figura(6.4, 3.4)
    barras = ax.bar(df["anio"].astype(str), df["auc"], color=config.AZUL, width=0.55)
    ax.axhline(umbral, color=config.ROJO, linestyle="--", linewidth=1.4)
    ax.text(len(df) - 0.5, umbral + 0.008, f"umbral {umbral:.2f}", color=config.ROJO, ha="right", fontsize=9)
    for barra, valor in zip(barras, df["auc"]):
        ax.text(barra.get_x() + barra.get_width() / 2, valor + 0.008, f"{valor:.3f}", ha="center", color=config.TINTA, fontsize=9)
    ax.set_ylim(0.5, 0.9)
    ax.set_ylabel("AUC", color=config.TINTA)
    ax.set_xlabel("Año dejado fuera del entrenamiento", color=config.TINTA)
    fig.tight_layout()
    return fig


def matriz_confusion(df: pd.DataFrame) -> Figure:
    """Matriz de confusión en Test, con conteos."""
    valores = df.to_numpy(dtype=float)
    mapa = LinearSegmentedColormap.from_list("osmi", ["#FFFFFF", config.AZUL_CLARO, config.AZUL])
    fig = Figure(figsize=(4.6, 3.8), dpi=150, facecolor="white")
    ax = fig.subplots()
    ax.imshow(valores, cmap=mapa, vmin=0, vmax=valores.max() * 1.15)
    ax.set_xticks(range(valores.shape[1]), ["No buscó", "Sí buscó"], color=config.TINTA)
    ax.set_yticks(range(valores.shape[0]), ["No buscó", "Sí buscó"], color=config.TINTA)
    ax.set_xlabel("Predicción del modelo", color=config.TINTA)
    ax.set_ylabel("Realidad", color=config.TINTA)
    for i in range(valores.shape[0]):
        for j in range(valores.shape[1]):
            es_error = i != j
            color = config.ROJO if es_error else (config.TINTA if valores[i, j] < valores.max() * 0.6 else "white")
            ax.text(j, i, f"{int(valores[i, j])}", ha="center", va="center", fontsize=16, fontweight="bold", color=color)
    for lado in ax.spines.values():
        lado.set_visible(False)
    fig.tight_layout()
    return fig


def modelo_reducido(df: pd.DataFrame) -> Figure:
    """AUC en validación cruzada y en Validation según el número de variables."""
    etiquetas = ["8 variables\n(final)", "2 variables\n(familia + beneficios)", "1 variable\n(familia)", "Sin\nantecedentes"]
    x = np.arange(len(df))
    ancho = 0.36
    fig, ax = _figura(7.0, 3.6)
    ax.bar(x - ancho / 2, df["auc_cv"], ancho, label="Validación cruzada (Train)", color=config.AZUL)
    ax.bar(x + ancho / 2, df["auc_validation"], ancho, label="Validation", color=config.AZUL_SUAVE)
    ax.set_xticks(x, etiquetas[: len(df)])
    ax.set_ylim(0.5, 0.85)
    ax.set_ylabel("AUC", color=config.TINTA)
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    fig.tight_layout()
    return fig


def aportes(df: pd.DataFrame) -> Figure:
    """Aporte de cada variable a la estimación, frente a la persona promedio (log-odds)."""
    datos = df.iloc[::-1]
    fig, ax = _figura(6.4, 3.4)
    colores = [config.AZUL if v > 0 else config.AZUL_SUAVE for v in datos["aporte"]]
    etiquetas = [config.NOMBRES_LEGIBLES.get(v, v) for v in datos["variable"]]
    ax.barh(etiquetas, datos["aporte"], color=colores)
    ax.axvline(0, color=config.GRIS, linewidth=0.8)
    ax.set_xlabel("Efecto en la probabilidad (log-odds, vs. persona promedio)", color=config.TINTA)
    fig.tight_layout()
    return fig
