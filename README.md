# Predicción del sueldo neto de perfiles IT en Argentina

TP final de **TA061 Aprendizaje Automático** (Prof. Dr. Hernán D. Merlino).

| Integrante | Legajo |
|---|---|
| Luka Araujo Grisolia | 110701 |
| Alfonso Pili | 112182 |
| Ignacio Zanoni Mutti | 110884 |
| Brayan Ricaldi | 103344 |

Estimamos el sueldo neto mensual de una persona que trabaja en IT en Argentina a partir de su perfil
(rol, seniority, experiencia, provincia, si cobra en dólares, tecnologías, etc.), con la encuesta de sueldos
de Sysarmy 2026.1. Seguimos los 11 pasos de la metodología de la materia y usamos AutoML (PyCaret y FLAML).
El modelo final (LightGBM) tiene un error medio de $0,94 M contra $1,26 M de la línea base (mediana por rol y seniority).

## Qué leer

1. **[Informe_TP_Sueldos_IT.pdf](Informe_TP_Sueldos_IT.pdf)**: el informe completo, con el apéndice de problemas encontrados.
2. Los notebooks en [`proyecto/notebooks/`](proyecto/notebooks/) están **ejecutados**: se pueden leer en GitHub con todas
   las tablas y gráficos sin correr nada.

| Notebook | Paso de la metodología |
|---|---|
| `01_eda.ipynb` | 3. Análisis exploratorio (manual, ydata-profiling y AutoViz) |
| `02_limpieza.ipynb` | 4. Data wrangling |
| `03_features.ipynb` | 5. Ingeniería de características (incluye AutoFeat) |
| `04_automl.ipynb` | 6 y 7. Selección del algoritmo y evaluación (PyCaret, FLAML, MLflow) |
| `05_explicabilidad.ipynb` | 8 y 9. SHAP, brecha de género y sesgos de la encuesta |
| `06_drift.ipynb` | 11. Drift entre ediciones (2025.2 vs. 2026.1) |

La calculadora (paso 10) está en [`proyecto/app/app.py`](proyecto/app/app.py).

## Estructura

```
Informe_TP_Sueldos_IT.pdf   informe final
README.md
proyecto/
  data/raw/                 encuestas originales de Sysarmy (2026.1 y 2025.2)
  data/processed/           datos limpios y tablas de resultados
  notebooks/                01_eda a 06_drift
  models/                   modelo entrenado (PyCaret) y configuración de la calculadora
  app/                      calculadora en Gradio y una prueba rápida
  informe/                  fuentes del informe (Markdown), gráficos y scripts para generar el PDF
  bitacora/                 registro de problemas (de acá sale el apéndice)
  requirements.txt          versiones exactas de las librerías
```

## Cómo correrlo

Hace falta [Miniconda](https://docs.anaconda.com/miniconda/) (o Anaconda) para crear un entorno con Python 3.11:
PyCaret 3.3.2 no funciona con versiones más nuevas. Lo probamos en Linux (Ubuntu) con 6 GB de RAM.

**1. Bajar el repositorio y crear el entorno** (una sola vez, tarda unos minutos):

```bash
git clone https://github.com/nachozzm/tp-sueldos-it.git tp_sueldos
cd tp_sueldos
conda create -n tp_sueldos python=3.11 -c conda-forge --override-channels -y
conda activate tp_sueldos
pip install -r proyecto/requirements.txt
```

**2. Probar la calculadora.** El modelo ya viene entrenado, no hace falta correr los notebooks:

```bash
python proyecto/app/probar_calculadora.py   # 5 perfiles de ejemplo, tiene que terminar con "Todo OK"
python proyecto/app/app.py                  # abre la calculadora en http://127.0.0.1:7860
```

**3. (Opcional) Reproducir todo desde cero.** Los notebooks se corren en orden, porque cada uno usa lo que guarda
el anterior (10 a 15 minutos en total):

```bash
python -m ipykernel install --user --name tp_sueldos --display-name "Python (tp_sueldos)"
cd proyecto/notebooks
jupyter notebook
```

y abrir cada notebook del `01` al `06` con el kernel *Python (tp_sueldos)* y correrlo entero. Los experimentos quedan
registrados en MLflow: `mlflow ui` desde la carpeta `proyecto/` y abrir http://localhost:5000.

Detalles que pueden aparecer:
- La primera vez, AutoViz (`01_eda`) descarga unos 440 MB de datos de NLTK.
- `requirements.txt` fija `setuptools<81` y `mlflow==2.13.2` a propósito: con versiones más nuevas, FLAML/AutoViz
  y el registro de experimentos de PyCaret dejan de funcionar (ver el apéndice del informe).

## Datos

Encuesta de sueldos de Sysarmy, ediciones 2026.1 y 2025.2, publicadas bajo licencia
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.es).
Descargadas desde los links "Dataset original" del blog de Sysarmy
(https://sysar.my/sueldos20261 y https://sysar.my/sueldos20252arg). Resultados oficiales: https://sueldos.openqube.io
