# osmi-treatment-prediction

Proyecto CRISP-DM de **Inteligencia de Datos** (Universidad del Cauca, Ingeniería de Sistemas) sobre salud mental en el sector tecnológico, con las encuestas de OSMI 2019–2022 (827 respuestas).

**Objetivo.** Analizar qué factores se asocian con haber buscado tratamiento profesional de salud mental y qué tan bien se puede predecir. El análisis es **grupal y exploratorio**: no sirve para diagnosticar ni para decidir sobre una persona.

**Resultado.** Regresión logística L2 (C = 0,03): AUC de 0,799 en Test (IC 95 %: 0,72 a 0,88). La señal se concentra en dos variables, antecedentes familiares y beneficios de salud mental del empleador. Los criterios de la Fase 1 se cumplen con el valor puntual pero sin holgura.

**App desplegada:** https://osmi-tratamiento.streamlit.app/

**Autoras:** Thalía Bernal Epe, Manuela Meneses Erazo, Andrea Realpe Muñoz · **Docente:** Néstor Díaz

## Estructura

```
docs/        informes por fase (fase1_… a fase6_…), presentación y ORGANIZACION.md
notebooks/   02_comprension_datos, 03_preparacion_datos, 04_modelado, 05_evaluacion
data/        processed/fase3, fase4, fase5: salidas de cada fase (ver data/README.md)
models/      modelo_final_v1.joblib (pipeline completo), su ficha .json y el manifiesto de la Fase 3
reports/     reporte final y figuras
app.py, vistas/, pages/, osmi_app/, tests/    aplicación Streamlit y sus pruebas
```

Por qué está ordenado así y qué decisiones se tomaron: [`docs/ORGANIZACION.md`](docs/ORGANIZACION.md).

## Reproducir

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cd notebooks
```

Ejecutar en orden `04_modelado.ipynb` y `05_evaluacion.ipynb` (*Restart & Run all*). Usan los datos de `data/processed/fase3/` y guardan sus resultados en `data/processed/fase4/`, `data/processed/fase5/`, `models/` y `reports/figures/`. Los notebooks 02 y 03 parten de los datos originales y los descargan con `kagglehub`.

## Aplicación

```bash
pip install -r requirements.txt
streamlit run app.py
```

Cuatro páginas: **Inicio** (resultado y alcance), **Hallazgos** (métricas y gráficos de la Fase 5), **Predicción** (formulario con las 8 variables y probabilidad estimada, con las variables que más pesaron) y **Acerca del proyecto**. Las respuestas del formulario no se guardan.

Estructura del código:

```
app.py        configuración, estilo y navegación
vistas/       una página por archivo (solo interfaz)
pages/        lanzador de compatibilidad: arranca app.py si la plataforma apunta a este archivo
osmi_app/    back sin dependencia de Streamlit: modelo.py (carga, validación, predicción),
              resultados.py (lee los CSV de la Fase 5), graficos.py, config.py, estilos.py;
              recursos.py es la única capa que usa la caché de Streamlit
tests/        pruebas del back y de la interfaz
.streamlit/   tema azul y rojo
```

Pruebas (48):

```bash
pip install -r requirements-dev.txt
pytest
```

Comprueban, entre otras cosas, que las opciones del formulario coinciden con las categorías con las que se entrenó el modelo, que las entradas inválidas se rechazan, que el modelo guardado reproduce el AUC de Validation (0,754) y que las páginas cargan y responden.

## Aviso

Es un prototipo exploratorio. Las asociaciones que muestra no son causales y la muestra es voluntaria y autorreportada, sin representatividad demostrada.
