# Organización del repositorio

Este documento explica cómo está ordenado el repositorio y por qué se tomaron las decisiones de orden que no son obvias.

## Criterio general

Cada fase de CRISP-DM tiene su informe, su notebook y sus salidas, y se nombran con el mismo número:

| Fase | Informe | Notebook | Salidas |
|---|---|---|---|
| 1. Comprensión del negocio | `docs/fase1_comprension_negocio/` | no aplica | — |
| 2. Comprensión de los datos | `docs/fase2_comprension_datos/` | `notebooks/02_comprension_datos.ipynb` | — |
| 3. Preparación de los datos | `docs/fase3_preparacion_datos/` | `notebooks/03_preparacion_datos.ipynb` | `data/processed/fase3/` |
| 4. Modelado | `docs/fase4_modelado/` | `notebooks/04_modelado.ipynb` | `data/processed/fase4/`, `models/` |
| 5. Evaluación | `docs/fase5_evaluacion/` | `notebooks/05_evaluacion.ipynb` | `data/processed/fase5/`, `reports/figures/` |
| 6. Despliegue | `docs/fase6_despliegue/` | `app.py`, `vistas/`, `pages/`, `osmi_app/`, `tests/` | — |

Las salidas de una fase quedan en su propia carpeta porque son la entrada de la siguiente. Así se ve de dónde sale cada archivo y no hay que adivinar qué notebook lo generó.

## Decisiones

**El notebook de la Fase 4 se dividió en dos (`04` y `05`).** El notebook original construía los modelos y además evaluaba el final en Test, calculaba los intervalos de confianza, la importancia por permutación y el cumplimiento de los criterios. Esa segunda mitad es la Fase 5. Separarlas tiene tres razones: cada fase queda reproducible por sí sola, Test se usa en un solo lugar y una sola vez (el `04` ya no lo toca), y la rúbrica pide que cada fase guarde sus resultados. El `04` termina guardando el pipeline final entrenado solo con Train; el `05` lo carga y lo evalúa. El código de las celdas se conservó tal cual; los cambios son el cálculo de rutas, el guardado de resultados y las gráficas a archivo. El notebook original completo está en `docs/fase4_modelado/archivo/`.

**El `05` incluye una comprobación con menos variables.** El informe de la Fase 5 recomienda probar un modelo reducido y la señal se concentra en `family_history` y `mental_health_benefits`. La comprobación usa solo Train y Validation, con el mismo modelo y el mismo C, y queda en el notebook para que el número que se cita sea reproducible. Es un análisis de apoyo posterior a la elección del modelo, no una selección nueva.

**El `04` lee los datos del repositorio y conserva la descarga desde Drive como alternativa.** Antes descargaba siempre los archivos con `gdown` desde una carpeta personal de Drive; si esa carpeta deja de ser accesible, el notebook no corre. Ahora usa `data/processed/fase3/` si existe y solo descarga si no está.

**Los CSV numerados del 01 al 06 están en `data/processed/fase3/`, no en la carpeta de la Fase 4.** En Drive estaban junto al informe de la Fase 4 porque ese notebook los usa, pero los genera el notebook de la Fase 3.

**Notebook de la Fase 3: se conserva la versión 3.** La versión 2 y el `.zip` de entrega quedaron en `docs/fase3_preparacion_datos/archivo/` por si hay que consultarlos; la versión 3 es la que produjo los archivos de `data/processed/fase3/`.

**Notebook de la Fase 2: no se incluyó la «Copia de».** Era idéntica al original (mismo contenido byte a byte).

**Los datos originales no se versionan.** Son públicos, se descargan con `kagglehub` en los notebooks 02 y 03, y los identificadores están en `models/manifest_v1.json`.

**Dos archivos de requisitos.** `requirements.txt` contiene solo lo que necesita la aplicación, para que el despliegue instale rápido; `requirements-dev.txt` agrega lo necesario para los notebooks. Las versiones de scikit-learn, pandas, numpy y scipy son las del entorno donde se entrenó (`manifest_v1.json`): el modelo se guarda con `joblib` y no se garantiza que cargue con otra versión de scikit-learn.

**`models/preprocessor_v1.joblib` es de la Fase 3 y el modelo final no lo necesita.** `modelo_final_v1.joblib` es un `Pipeline` que ya incluye el preprocesamiento; el preprocesador de la Fase 3 queda como artefacto de esa fase.

## Verificación

Se ejecutaron los notebooks `04` y `05` desde cero con Python 3.13.18, scikit-learn 1.6.1, pandas 2.2.3 y numpy 2.1.3 (las versiones del manifiesto). Los resultados coinciden con los informes de las Fases 4 y 5: AUC de 0,754 en Validation y 0,799 en Test, intervalos de confianza de Test, matriz de confusión 54/12/20/39, importancia por permutación de 0,176 y 0,042, AUC por año de 0,701 a 0,827, y los seis criterios cumplidos con el valor puntual.

## Pendiente

- Los notebooks `02` y `03` descargan los datos con `kagglehub` y no se volvieron a ejecutar al ordenar el repositorio. El `02` tiene 11 celdas de código sin ejecutar en la copia guardada.
- Fase 6: informe de despliegue y monitoreo.
