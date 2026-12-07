"""Estilo visual de la app: CSS y plantillas HTML (cabecera, tarjetas, avisos).

Las plantillas siguen la idea de la práctica del curso (cabecera + tarjetas con
HTML), con la paleta azul y rojo del proyecto. Diseño plano: sin franjas de color
en los bordes, degradados ni sombras; la jerarquía la dan el tamaño y el color del texto. Todo el texto dinámico pasa por
`html.escape` antes de insertarse.
"""

from __future__ import annotations

import base64
from functools import lru_cache
from html import escape

from osmi_app import config

CSS = f"""
<style>
  .block-container {{ padding-top: 2.2rem; max-width: 1180px; }}
  h1, h2, h3 {{ color: {config.AZUL_OSCURO}; font-family: Cambria, Georgia, serif; font-weight: 600; }}
  h2 {{ margin-top: 1.2rem; }}

  .osmi-cabecera {{
      background: {config.AZUL_OSCURO}; border-radius: 4px; padding: 1.6rem 2rem; margin-bottom: 1.6rem; color: white;
      display: flex; align-items: center; justify-content: space-between; gap: 2rem;
  }}
  .osmi-cabecera h1 {{ color: white; margin: 0; font-size: 1.9rem; padding: 0; }}
  .osmi-cabecera img {{ height: 52px; flex-shrink: 0; }}
  .osmi-cabecera p {{ color: {config.AZUL_CLARO}; margin: .4rem 0 0 0; font-size: 1rem; }}

  .osmi-tarjeta {{
      background: {config.GRIS_CLARO}; border-radius: 4px; padding: 1.1rem 1.3rem; margin-bottom: 1rem; height: 100%;
  }}
  .osmi-tarjeta.roja h4 {{ color: {config.ROJO}; }}
  .osmi-tarjeta h4 {{ margin: 0 0 .5rem 0; color: {config.AZUL_OSCURO}; font-size: 1.05rem; }}
  .osmi-tarjeta p, .osmi-tarjeta li {{ color: {config.TINTA}; font-size: .95rem; line-height: 1.5; }}
  .osmi-tarjeta ul {{ margin: .2rem 0 0 1.1rem; padding: 0; }}

  .osmi-metrica {{ padding: .4rem 1.1rem .4rem 0; border-right: 1px solid #D5DEEA; }}
  .osmi-metrica .valor {{ font-size: 2.4rem; font-weight: 700; color: {config.AZUL}; line-height: 1.1; font-family: Georgia, serif; }}
  .osmi-metrica .nombre {{ font-size: .85rem; color: {config.TINTA}; font-weight: 600; text-transform: uppercase; letter-spacing: .05em; }}
  .osmi-metrica .detalle {{ font-size: .8rem; color: {config.GRIS}; margin-top: .2rem; }}

  .osmi-aviso {{
      background: #FBEDED; border-radius: 4px; padding: .8rem 1.1rem; color: {config.TINTA}; font-size: .92rem; margin: 1rem 0;
  }}

  .osmi-nota {{
      background: {config.GRIS_CLARO}; border-radius: 4px; padding: .8rem 1.1rem; color: {config.TINTA}; font-size: .92rem; margin: 1rem 0;
  }}

  .osmi-resultado {{
      background: {config.GRIS_CLARO}; border-radius: 4px; padding: 1.4rem 1.6rem; margin: .6rem 0 1rem 0;
  }}
  .osmi-resultado .porcentaje {{ font-size: 3.2rem; font-weight: 700; line-height: 1; font-family: Georgia, serif; }}
  .osmi-resultado .banda {{ font-size: 1.05rem; margin-top: .3rem; color: {config.TINTA}; }}
  .osmi-barra {{ background: white; border-radius: 2px; height: 10px; margin: .9rem 0 .2rem 0; overflow: hidden; }}
  .osmi-barra > div {{ height: 100%; }}
  .osmi-escala {{ display: flex; justify-content: space-between; font-size: .75rem; color: {config.GRIS}; }}

</style>
"""


@lru_cache(maxsize=1)
def _logos_blanco_b64() -> str:
    return base64.b64encode(config.LOGOS_BLANCO_PATH.read_bytes()).decode("ascii")


def cabecera(titulo: str, subtitulo: str, con_logos: bool = False) -> str:
    """Banda azul con el título. Con `con_logos`, muestra los logos en blanco a la derecha."""
    logos = (
        f'<img alt="Universidad del Cauca y OSMI" src="data:image/png;base64,{_logos_blanco_b64()}">'
        if con_logos
        else ""
    )
    return (
        f'<div class="osmi-cabecera"><div><h1>{escape(titulo)}</h1>'
        f"<p>{escape(subtitulo)}</p></div>{logos}</div>"
    )


def tarjeta(titulo: str, cuerpo_html: str, roja: bool = False) -> str:
    """`cuerpo_html` es HTML propio de la app (nunca texto de la persona usuaria)."""
    clase = "osmi-tarjeta roja" if roja else "osmi-tarjeta"
    return f'<div class="{clase}"><h4>{escape(titulo)}</h4>{cuerpo_html}</div>'


def metrica(nombre: str, valor: str, detalle: str = "") -> str:
    extra = f'<div class="detalle">{escape(detalle)}</div>' if detalle else ""
    return (
        f'<div class="osmi-metrica"><div class="nombre">{escape(nombre)}</div>'
        f'<div class="valor">{escape(valor)}</div>{extra}</div>'
    )


def aviso(texto: str) -> str:
    return f'<div class="osmi-aviso">{escape(texto)}</div>'


def nota(texto: str) -> str:
    """Información neutra (por ejemplo, privacidad). Para advertencias se usa `aviso`."""
    return f'<div class="osmi-nota">{escape(texto)}</div>'


def resultado(probabilidad: float, banda: str) -> str:
    """Tarjeta con el porcentaje, una barra de 0 a 100 % y la lectura en palabras."""
    # Un solo color: una probabilidad alta de haber buscado tratamiento no es una alarma.
    color = config.AZUL
    texto = {
        "baja": "Perfil de probabilidad baja",
        "intermedia": "Perfil de probabilidad intermedia",
        "alta": "Perfil de probabilidad alta",
    }[banda]
    pct = round(probabilidad * 100)
    return (
        '<div class="osmi-resultado">'
        f'<div class="porcentaje" style="color:{color}">{pct} %</div>'
        f'<div class="banda">{texto} de haber buscado tratamiento profesional</div>'
        f'<div class="osmi-barra"><div style="width:{pct}%; background:{color}"></div></div>'
        '<div class="osmi-escala"><span>0 %</span><span>50 %</span><span>100 %</span></div>'
        "</div>"
    )
