"""Configuración central de la app: rutas, paleta y definición de los campos del formulario.

Las listas de categorías son las que aprendió el OneHotEncoder del modelo final
(ver models/modelo_final_v1.json y docs/ORGANIZACION.md). Si el modelo se vuelve
a entrenar con otras categorías, el test `test_campos_coinciden_con_el_modelo`
falla y avisa que hay que actualizar este archivo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

# --- Rutas -------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parents[1]
MODELO_PATH = RAIZ / "models" / "modelo_final_v1.joblib"
FICHA_PATH = RAIZ / "models" / "modelo_final_v1.json"
FASE5_DIR = RAIZ / "data" / "processed" / "fase5"
FASE3_DIR = RAIZ / "data" / "processed" / "fase3"
FIGURAS_DIR = RAIZ / "reports" / "figures"
LOGOS_PATH = RAIZ / "assets" / "logos.png"  # Unicauca + OSMI, a color
LOGOS_BLANCO_PATH = RAIZ / "assets" / "logos_blanco.png"  # para fondos oscuros

# --- Paleta (la de las diapositivas: azul institucional y rojo) ---------------
AZUL = "#1F497D"
AZUL_OSCURO = "#14304F"
AZUL_CLARO = "#C9DAF8"
AZUL_SUAVE = "#9DB2CF"
# El rojo se reserva para lo que de verdad es una advertencia o un error
# (umbrales, errores del modelo, limitaciones). No se usa como decoración.
ROJO = "#990000"
ROJO_VIVO = "#CC0000"
TINTA = "#25363A"
GRIS = "#5C696C"
GRIS_CLARO = "#EEF2F7"

# Proporción de "sí buscó tratamiento" en las 827 respuestas (Fase 2). Un test la verifica.
TASA_BASE = 0.532

# --- Interpretación del resultado ---------------------------------------------
# Bandas descriptivas para comunicar la probabilidad. No son umbrales de decisión
# validados: el proyecto solo evaluó el corte de 0.5 de la regresión logística.
BANDA_BAJA = 0.40
BANDA_ALTA = 0.60


@dataclass(frozen=True)
class Campo:
    """Una variable de entrada: nombre en el modelo, texto para la persona y opciones.

    `opciones` mapea el valor que espera el modelo -> la etiqueta que se muestra.
    """

    nombre: str
    etiqueta: str
    ayuda: str
    opciones: dict[str, str] = field(default_factory=dict)


CAMPOS_CATEGORICOS: tuple[Campo, ...] = (
    Campo(
        "grupo_edad",
        "Grupo de edad",
        "Rango de edad de la persona.",
        {
            "18-24": "18-24",
            "25-34": "25-34",
            "35-44": "35-44",
            "45-54": "45-54",
            "55+": "55 o más",
            "No informado": "Prefiero no informar",
        },
    ),
    Campo(
        "es_independiente",
        "Situación laboral",
        "Si trabaja por cuenta propia, algunas preguntas sobre el empleador no aplican.",
        {"0": "Trabajo en una organización", "1": "Soy independiente / autónomo"},
    ),
    Campo(
        "company_size",
        "Tamaño de la empresa",
        "Número de personas que trabajan en la organización.",
        {
            "1-5": "1 a 5",
            "6-25": "6 a 25",
            "26-100": "26 a 100",
            "100-500": "100 a 500",
            "500-1000": "500 a 1000",
            "Más de 1000": "Más de 1000",
            "No aplica": "No aplica",
        },
    ),
    Campo(
        "family_history",
        "Antecedentes familiares de salud mental",
        "Es la variable con más peso en el modelo (ver página Hallazgos).",
        {"Yes": "Sí", "No": "No", "I don't know": "No sé"},
    ),
    Campo(
        "tech_company",
        "Trabaja en una empresa de tecnología",
        "La actividad principal de la empresa es tecnológica.",
        {"Yes": "Sí", "No": "No", "No aplica": "No aplica"},
    ),
    Campo(
        "tech_role",
        "Tiene un rol técnico",
        "Su cargo es técnico (desarrollo, datos, infraestructura, etc.).",
        {"Yes": "Sí", "No": "No", "No aplica": "No aplica"},
    ),
    Campo(
        "mental_health_benefits",
        "El empleador ofrece beneficios de salud mental",
        "Segunda variable con más peso en el modelo.",
        {
            "Yes": "Sí",
            "No": "No",
            "I don't know": "No sé",
            "Not eligible for coverage / NA": "No es elegible / no aplica",
            "No aplica": "No aplica",
        },
    ),
)

CAMPO_NUMERICO = "employer_mh_importance"
ETIQUETA_NUMERICA = "Importancia que el empleador da a la salud mental (0 a 10)"
RANGO_NUMERICO = (0.0, 10.0)

VARIABLES_MODELO: tuple[str, ...] = (
    CAMPO_NUMERICO,
    *(c.nombre for c in CAMPOS_CATEGORICOS),
)

# Nombres legibles para gráficos y explicaciones.
NOMBRES_LEGIBLES: dict[str, str] = {
    "family_history": "Antecedentes familiares",
    "mental_health_benefits": "Beneficios de salud mental",
    "grupo_edad": "Grupo de edad",
    "tech_role": "Rol técnico",
    "employer_mh_importance": "Importancia que da el empleador",
    "tech_company": "Empresa de tecnología",
    "company_size": "Tamaño de la empresa",
    "es_independiente": "Situación laboral",
}
