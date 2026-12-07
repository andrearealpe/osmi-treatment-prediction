"""Lanzador de compatibilidad. La app real arranca en app.py.

Si la plataforma quedó apuntando a este archivo como principal (Streamlit Cloud
no permite cambiarlo después de crear la app), este script ejecuta app.py tal cual.
Las páginas de la app viven en vistas/.
"""

import runpy
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

runpy.run_path(str(RAIZ / "app.py"), run_name="__main__")
