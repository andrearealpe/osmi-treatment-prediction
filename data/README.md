# Datos

Los datos originales **no se guardan en el repositorio**: son las encuestas públicas de OSMI en Kaggle y los notebooks 02 y 03 las descargan con `kagglehub`
(`osmihelp/osmi-mental-health-in-tech-survey-2019`, `osmihelp/osmi-2020-mental-health-in-tech-survey-results`,
`osmihelp/osmh-2021-mental-health-in-tech-survey-results`, `osmihelp/osmh-mental-health-in-tech-survey-2022`).

Lo que sí se guarda es lo que produce cada fase, porque es la entrada de la siguiente.

## `processed/fase3/` — salida de la Fase 3 (preparación)

| Archivo | Contenido |
|---|---|
| `01_limpio_estandarizado.csv` | Cuatro encuestas integradas y limpias |
| `01_nulos_restantes.csv` | Valores faltantes que quedaron después de la limpieza |
| `02_dataset_modelo_v1.csv` | Dataset final para modelar (827 filas, 10 columnas) |
| `02_seleccion_atributos.csv` | Decisión sobre cada atributo y su motivo |
| `03_train_v1.csv`, `04_validation_v1.csv`, `05_test_v1.csv` | Partición 70/15/15 (578, 124 y 125 filas), estratificada por año y objetivo |
| `03_train_folds_v1.csv` | Pliegue (0 a 4) asignado a cada fila de Train para la validación cruzada |
| `06_*_transformado_v1.csv` | Train, Validation y Test ya preprocesados (30 columnas) |

## `processed/fase4/` — salida de la Fase 4 (modelado)

`04_comparacion_modelos_v1.csv`: los cinco modelos ajustados con su AUC en validación cruzada, Train y Validation, y la brecha entre Train y Validation.

## `processed/fase5/` — salida de la Fase 5 (evaluación)

Métricas con intervalos de confianza, matriz de confusión de Test, importancia por permutación, estabilidad por año, cumplimiento de los criterios de la Fase 1 y el análisis del modelo reducido.
