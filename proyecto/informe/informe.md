# Predicción del sueldo neto de perfiles IT en Argentina

**TA061 Aprendizaje Automático** · Prof. Dr. Hernán D. Merlino

| Integrante | Legajo |
|---|---|
| Luka Araujo Grisolia | 110701 |
| Alfonso Pili | 112182 |
| Ignacio Zanoni Mutti | 110884 |
| Brayan Ricaldi | 103344 |

Fecha: 2 de diciembre de 2026

Código y datos: carpeta `proyecto/` del repositorio (notebooks `01_eda` a `06_drift`, calculadora en `app/`, bitácora en `bitacora/`).

---

## 1. Definición del problema

Queremos estimar el **sueldo neto mensual en pesos** de una persona que trabaja en IT en Argentina a partir de su perfil:
rol, seniority, experiencia, provincia, tipo de contrato, si cobra en dólares, tecnologías que usa, etc.
Le sirve a un recruiter para armar una oferta y a cualquiera para saber si está bien pago.
Es un problema de **regresión** supervisada.

**1.1. ¿Se resolvió antes?** Sysarmy publica cada semestre los resultados de su encuesta con medianas por rol y seniority
(sueldos.openqube.io). No es un modelo predictivo, pero es la referencia natural: la tomamos como línea base.
[completar si encontramos otros trabajos que usen estos datos]

**1.2. Datos.** Encuesta de sueldos de Sysarmy, licencia CC BY-NC-SA 4.0, descargada desde los links "Dataset original"
del blog de Sysarmy. Usamos una sola edición para entrenar, para no mezclar sueldos de distintos momentos con inflación,
y la anterior para ver drift.

| Edición | Respuestas | Columnas | Uso |
|---|---|---|---|
| 2026.1 | 4.939 | 60 | Entrenar y evaluar |
| 2025.2 | 3.748 | 56 | Drift |

**1.3. Algoritmos.** Al ser regresión sobre datos tabulares, los candidatos son regresiones lineales y modelos de árboles
(Random Forest, Gradient Boosting, LightGBM, XGBoost). La elección la hicimos con AutoML (PyCaret y FLAML).

**1.4. Problemas que anticipamos.** La encuesta es voluntaria (sesgo de quién responde), los sueldos se cargan a mano
(errores de tipeo), hay inflación entre ediciones y hay mucha más gente de CABA y developers que del resto.
Todos aparecieron; están en el apéndice.

## 2. Métrica

- **MAE** (error absoluto medio) en pesos: se entiende directo ("el modelo se equivoca en promedio $X") y no se deja
  dominar por unos pocos sueldos muy altos como el RMSE.
- **MAPE** como complemento, para leer el error en porcentaje.
- **Línea base:** la mediana de sueldo por rol y seniority, calculada en train. Es lo que ya publica Sysarmy.
  El modelo tiene que ganarle; si no, no aporta.

Separamos un 20% de test al principio (`random_state=42`) y usamos siempre el mismo en todos los notebooks.

## 3. Análisis exploratorio (`01_eda.ipynb`)

Hicimos una revisión a mano (tipos, nulos, únicos, duplicados) y otra automática con **ydata-profiling**
(`informe/eda/profiling_2026_1.html`) y **AutoViz** (`informe/eda/autoviz/`).

Lo principal:

- **Sueldo neto:** 4.717 respuestas lo tienen. Mediana $2,75 M; la mitad entre $1,85 M y $4 M. La asimetría
  es enorme (44) por **errores de carga**: 7 valores menores a $10.000 (cargados en millones o en dólares),
  28 con un cero de menos (neto ≈ 8% del bruto), 44 con un cero de más o el sueldo anual (neto > 2 veces el bruto).
  El máximo es $653 M.
- El **bruto** está validado por el formulario (de $200 mil a $20 M) y el neto no. Cruzar neto con bruto fue lo que
  permitió detectar los errores. **Ninguna de las dos herramientas automáticas lo detectó.**
- **Dólares:** 32% tiene algo dolarizado. Los que cobran todo en dólares tienen una mediana de $5 M contra $2,5 M del resto.
- **Roles:** 105 distintos, 77 con menos de 10 respuestas (texto libre). De las 173 combinaciones rol × seniority,
  94 tienen menos de 5 respuestas.
- **Provincias:** CABA 50% y Buenos Aires 22%. Nueve provincias tienen menos de 20 respuestas.
- Otros datos imposibles: edades de 99, 666 y 999; hasta 2.500 personas a cargo; una fila duplicada.

Comparando herramientas: ydata-profiling marcó nulos, desbalance, asimetría y el duplicado; AutoViz sacó la única
columna constante. Las dos ayudan a recorrer rápido 60 columnas, pero los problemas que más importaban salieron de
mirar los datos con una pregunta concreta.

## 4. Data Wrangling (`02_limpieza.ipynb`)

| Paso | Quedan | Se sacan |
|---|---|---|
| Respuestas originales | 4.939 | |
| Con sueldo neto | 4.717 | 222 |
| Sin duplicados exactos | 4.716 | 1 |
| Solo Full-Time | 4.515 | 201 |
| Neto entre 0,4 y 1,1 veces el bruto | 4.363 | 152 |
| Neto de al menos $500.000 | 4.348 | 15 |

- **Neto/bruto entre 0,4 y 1,1:** con aportes y ganancias el neto de un sueldo mensual no baja del 40% del bruto
  ni lo supera. Afuera de ese rango están los errores de carga. Los borramos en vez de corregirlos porque no hay forma
  segura de saber cuál fue el error.
- **Part-time afuera:** cobran la mitad y son pocos; la calculadora es para jornada completa.
- **El bruto sale del dataset:** sabiendo el bruto, el neto sale casi directo (fuga de información).
- Sacamos opiniones sobre el propio sueldo (son consecuencia, no causa), ajustes del semestre, texto libre y la sección
  de entrevistas.
- Faltantes: en estudios y guardias (64% y 76% vacíos) el vacío es gente que eligió no seguir contestando; lo dejamos
  como categoría "No respondió" en vez de imputar. En `pagos_en_dolares` el vacío significa "no cobra en dólares".
- Edades imposibles a vacío, personas a cargo recortadas en 33 (percentil 99), roles con menos de 10 respuestas a "Otros"
  (quedan 28 roles).

## 5. Ingeniería de características (`03_features.ipynb`)

- **Tecnologías y beneficios:** venían en una celda separada por comas. Cada opción marcada por al menos el 5% de las
  personas pasa a una columna sí/no (65 columnas) y contamos los beneficios. Hubo que separar solo por las comas que están
  fuera de paréntesis, porque opciones como "Microsoft Azure (Tables, CosmosDB, SQL, etc)" se partían en pedazos.
- **Variables a mano:** cobra en dólares, tamaño de empresa como número ordenado (1 a 11), tiene título, provincias chicas
  agrupadas en "Otras".
- **AutoFeat:** generó 28 a 31 variables combinando las numéricas (ej. `edad³ × días en la oficina³`).
  Comparación con el mismo modelo lineal sobre el mismo test:

| Conjunto | MAE | MAPE |
|---|---|---|
| Numéricas originales | $1,32 M | 43% |
| AutoFeat | $1,26 M | 42% |
| Línea base | $1,26 M | 41% |
| Variables a mano | $1,00 M | 34% |

AutoFeat mejora a las numéricas pero no a la línea base: la información fuerte está en las categorías, que AutoFeat no
combina. Además sus variables no se pueden explicar y cambian entre corridas. **No las usamos.** El dataset final tiene
4.348 filas: 86 variables para el modelo, más el género (que se guarda para el capítulo 9) y el sueldo.

## 6. Selección del algoritmo (`04_automl.ipynb`)

Usamos **PyCaret** (módulo de regresión) y **FLAML**, con el sueldo en millones de pesos.

- PyCaret: `setup` (con `transform_target=True` por la asimetría y `seniority` como ordinal) → `compare_models`
  (18 modelos, validación cruzada de 5 folds) → `tune_model` → `finalize_model`. Todo registrado en MLflow.
- En `compare_models` ganan los modelos de árboles: LightGBM (MAE 0,89 en CV), Random Forest (0,92),
  Gradient Boosting (0,92) y XGBoost (0,93). Los lineales quedan cerca (Ridge 0,96).
- `tune_model` (25 combinaciones) no mejoró a LightGBM; PyCaret se quedó con el original.
- FLAML, con 5 minutos de presupuesto, eligió un XGBoost de 3.477 árboles.
- **El género no entra al modelo**: una calculadora no debería ofrecer menos plata por ser mujer. La brecha la
  analizamos aparte (capítulo 9).

## 7. Evaluación de la métrica

Sobre el test (870 personas que ningún modelo vio):

| Modelo | MAE | MAPE | MAE en train | Tiempo |
|---|---|---|---|---|
| Línea base (mediana rol × seniority) | $1,26 M | 41% | | |
| Ridge con variables a mano | $1,00 M | 34% | | |
| **PyCaret: LightGBM** | **$0,94 M** | **32%** | $0,58 M | 54 s |
| FLAML: XGBoost | $0,93 M | 34% | $0,02 M | 309 s |

- Los dos AutoML le ganan a la línea base por un 25%.
- El XGBoost de FLAML **memoriza** train (error de $18 mil) y en test queda casi igual que LightGBM.
  LightGBM también sobreajusta (la mitad del error en train) pero mucho menos.
- **Elegimos el LightGBM de PyCaret**: mismo error, menos sobreajuste, 6 veces más rápido y se integra con SHAP
  y con la calculadora.
- El error sigue siendo grande: ~$0,94 M sobre una mediana de $2,8 M. Con lo que pregunta la encuesta no se puede
  explicar todo el sueldo (falta la empresa, la negociación, el tipo de cambio que usa cada una).

## 8. Explicación del modelo (`05_explicabilidad.ipynb`)

Con SHAP (`interpret_model` de PyCaret), las variables que más pesan son los años de experiencia (14% de la importancia),
cobrar todo en dólares (10%), el rol (8%) y ser Senior (5%). Después vienen el tamaño de la empresa, la cantidad de
beneficios, las personas a cargo y tecnologías como Kubernetes y AWS. Trabajar 100% presencial y no tener bono
bajan el sueldo. Todo coincide con lo que se veía en el EDA.

![SHAP](explicabilidad/SHAP%20summary.png)

Ojo: como el modelo aprende sobre el sueldo transformado, los valores de SHAP sirven para ordenar las variables y ver
para qué lado empujan, no para decir "esto suma tantos pesos".

## 9. Detección de sesgos

**Brecha de género** (Hombre Cis vs. Mujer Cis; el resto de las categorías tiene muy pocos casos):

| Comparación | Brecha |
|---|---|
| Cruda (mediana) | -19% |
| A igual rol y seniority | -4% |
| Regresión controlando rol, seniority, experiencia, provincia, dólares, contrato, modalidad y tamaño | -7% (IC 95%: -10% a -4%) |

La mayor parte de la brecha cruda viene de que hombres y mujeres están en roles y condiciones distintas, pero a igual
perfil queda entre un 4% y un 7% sin explicar.

**El modelo la reproduce aunque no usa el género:** en test predice para las mujeres una mediana 14% menor
(la real es 17% menor). Lo aprende de las otras variables. Sacar el género no hace al modelo "justo"; lo que sí
garantiza es que dos perfiles idénticos reciban la misma predicción.

**Sesgo de la encuesta:** 51% CABA, 78% hombres, 34% developers, 59% Senior. Representa a quien sigue a Sysarmy,
no al mercado IT argentino. Aun así, el error relativo es parecido en todas las regiones (32% a 35% del sueldo).
Donde más se equivoca es con quienes cobran parte en dólares o tienen el sueldo dolarizado (40% y 47%) y con los managers.

![Error por rol](explicabilidad/error_por_rol.png)

## 10. Interfaz para producción (`app/app.py`)

Una calculadora en **Gradio**. Se cargan provincia, rol, seniority, experiencia, edad, contrato, dólares, modalidad,
tamaño de empresa, personas a cargo, bono y tecnologías; lo que no se pregunta se completa con el valor más común.
Devuelve el sueldo estimado y un rango: en el test, la mitad de las personas cobra entre 0,81 y 1,26 veces la
predicción. No usa el género.

```
conda activate tp_sueldos
python app/app.py
```

## 11. Pasaje a producción (MLOps) y drift (`06_drift.ipynb`)

- **Experimentos:** todo `compare_models`, `tune_model` y FLAML quedan en MLflow (`mlruns/`, se ven con `mlflow ui`).
- **Modelo:** `save_model` de PyCaret guarda el pipeline completo (preprocesamiento + modelo) en `models/pycaret_sueldos.pkl`.
- **Reproducibilidad:** entorno conda con versiones fijas en `requirements.txt`, rutas relativas en todos los notebooks,
  `random_state=42` en todos los cortes.

**Drift entre 2025.2 y 2026.1.** Aplicamos a 2025.2 exactamente la misma limpieza y medimos el cambio de cada variable
(Kolmogorov-Smirnov para numéricas, PSI y chi² para categóricas):

![Sueldo por edición](drift/sueldo_por_edicion.png)

- La mediana del sueldo subió 15% ($2,44 M → $2,80 M) y todos los cuartiles subieron parecido: es un corrimiento de nivel.
- De las 87 variables (las 86 del modelo y el género), 86 no cambian (PSI < 0,1). Los tests marcan 25 como significativas, pero con ~4.000 filas
  cualquier diferencia mínima da p < 0,05.
- **Drift de esquema:** el formulario cambió la lista de roles (renombró dos, agregó tres y sacó uno). Sin corregirlo,
  el rol aparecía con un cambio "fuerte". En producción esto no da error: las categorías nuevas caen en "Otros" en silencio.

| Modelo (evaluado en test 2026.1) | MAE | Predicción / real |
|---|---|---|
| Entrenado con 2025.2 | $0,99 M | 0,87 |
| Entrenado con 2025.2 × 1,148 | $0,90 M | 1,00 |
| Entrenado con 2026.1 | $0,94 M | 0,99 |

El modelo viejo subestima un 13%, pero multiplicándolo por el aumento de la mediana anda igual que el nuevo.
**Lo que envejece es el nivel, no la relación entre las variables y el sueldo.** Para mantener la calculadora alcanza con
reajustar por la mediana de cada edición nueva y reentrenar cuando cambie el formulario.

## Conclusiones

- El modelo (LightGBM con PyCaret) le gana a la mediana por rol y seniority por un 25%: MAE de $0,94 M contra $1,26 M.
  Es una mejora real pero el error sigue siendo alto para una calculadora individual; por eso mostramos un rango.
- Lo que más trabajo llevó no fue el modelado sino los datos: sueldos mal cargados, roles en texto libre, listas con comas
  adentro, cambios de formulario entre ediciones. Las herramientas automáticas de EDA no detectaron los errores más importantes.
- AutoML resolvió bien la selección del algoritmo, pero hubo que controlar el sobreajuste (FLAML) y no sirvió
  para generar variables (AutoFeat).
- El modelo reproduce la brecha de género aunque no use el género, porque está en los datos.
- El drift entre ediciones es casi todo inflación y se corrige con un factor.

**Limitaciones:** la encuesta es voluntaria y no representa al mercado; el sueldo depende de cosas que no se preguntan;
el modelo vale para una edición y hay que reajustarlo.

Los problemas encontrados durante el trabajo están en el **Apéndice** (`apendice_problemas.md`).
