# Apéndice: problemas encontrados

Registro de los problemas que aparecieron durante el trabajo, en el orden en que pasaron. Para cada uno se indica qué pasó, a qué afectó, por qué pasó y qué decidimos. La fuente es `bitacora/bitacora_problemas.csv`.

| Etapa | Problemas |
|---|---|
| Preparación del entorno | 7 |
| Obtención de los datos | 3 |
| Análisis exploratorio (cap. 3) | 6 |
| Limpieza (cap. 4) | 6 |
| Ingeniería de características (cap. 5) | 4 |
| Selección y evaluación del modelo con AutoML (cap. 6 y 7) | 8 |
| Explicación del modelo y sesgos (cap. 8 y 9) | 4 |
| Producción y drift (cap. 10 y 11) | 5 |
| Informe | 2 |
| **Total** | **45** |

## Preparación del entorno

**A.1. La carpeta de la materia esta en OneDrive y la ruta tiene espacios y tildes** (2026-11-17)

- Impacto: Riesgo de errores de lectura/escritura en algunas librerias y conflictos de sincronizacion
- Causa: Ruta con caracteres no ASCII + sincronizacion de OneDrive
- Decisión: Proyecto en C:\tp_sueldos (ruta simple, fuera de OneDrive)

**A.2. FLAML, ydata-profiling, AutoViz y XGBoost fallan al importar: NameError/ModuleNotFoundError 'pkg_resources'** (2026-11-17)

- Impacto: Las herramientas de AutoEDA y AutoML no funcionan
- Causa: setuptools >= 81 elimino pkg_resources y esas librerias todavia lo usan (se habia instalado setuptools 84.2.1)
- Decisión: Fijar setuptools<81 (queda 80.10.2) y agregarlo al requirements.txt
- Evidencia: Prueba de imports antes y despues del cambio

**A.3. pip freeze no incluye setuptools y si incluye paquetes solo de Windows (pywin32, pywinpty)** (2026-11-17)

- Impacto: Un compañero que instale con requirements.txt repetiria el error de pkg_resources y en Linux la instalacion fallaria
- Causa: Comportamiento por defecto de pip freeze
- Decisión: Agregar setuptools<81 a mano y marcar pywin32/pywinpty con ; sys_platform == "win32"
- Evidencia: requirements.txt

**A.4. Al pasar a Linux no existe conda ni el entorno tp_sueldos (solo Python 3.12 del sistema, sin pandas)** (2026-11-20)

- Impacto: No se puede correr ningun notebook hasta reinstalar
- Causa: El entorno conda no viaja con el proyecto: hay que recrearlo en cada maquina
- Decisión: Reinstalar Miniconda y crear tp_sueldos con Python 3.11 desde requirements.txt (pasos 3.1 a 3.3 del instructivo)
- Evidencia: Salida de which conda: orden no encontrada

**A.5. requirements.txt tiene la linea packaging @ file:///home/conda/feedstock_root/... en lugar de una version** (2026-11-20)

- Impacto: pip install -r requirements.txt falla en cualquier otra maquina porque esa ruta no existe
- Causa: pip freeze escribe la ruta local cuando el paquete lo instalo conda y no pip
- Decisión: Reemplazar la linea por packaging con version fija
- Evidencia: requirements.txt linea 177

**A.6. requirements.txt viene de Windows con BOM y fin de linea CRLF** (2026-11-20)

- Impacto: Riesgo de que alguna herramienta lea mal la primera linea (setuptools<81) o muestre caracteres raros
- Causa: Archivo guardado con un editor de Windows
- Decisión: Convertir a UTF-8 sin BOM y LF
- Evidencia: Salida de file requirements.txt: UTF-8 (with BOM) text with CRLF line terminators

**A.7. El proyecto llego como tp_sueldos.tar.gz dentro de una carpeta con espacios (Escritorio/TP Final AA)** (2026-11-20)

- Impacto: Se repite el riesgo de rutas con espacios ya visto en Windows; el instructivo asume ~/tp_sueldos
- Causa: Copia manual del archivo desde Windows
- Decisión: Como los notebooks usan rutas relativas no se rompe nada; se puede mover a ~/tp_sueldos si da problemas
- Evidencia: Ruta actual del proyecto

## Obtención de los datos

**A.8. En sueldos.openqube.io no aparece un link a los datos crudos** (2026-11-17)

- Impacto: Demora para empezar el EDA
- Causa: La web de resultados no ofrece descarga
- Decisión: RESUELTO: el post de resultados del blog de Sysarmy tiene un link 'Dataset original' (sysar.my/sueldos20261 y sysar.my/sueldos20252arg) que lleva a planillas publicas de Google Sheets; se exportaron como CSV
- Evidencia: Archivos data/raw/sysarmy_2026_1.csv y sysarmy_2025_2.csv

**A.9. El CSV trae 9 filas de texto (instrucciones y licencia) antes de los encabezados** (2026-11-17)

- Impacto: pd.read_csv directo lee mal las columnas
- Causa: Formato de la planilla original
- Decisión: Leer con pd.read_csv(ruta, skiprows=9)
- Evidencia: Inspeccion de las primeras filas del archivo

**A.10. Las ediciones no tienen las mismas columnas (2026.1: 60, 2025.2: 56)** (2026-11-17)

- Impacto: Hay que alinear columnas para comparar ediciones (drift)
- Causa: Cada edicion agrega o quita preguntas (ej. IDE con IA, mejores empresas)
- Decisión: Para el drift usar solo las columnas comunes
- Evidencia: Listado de columnas de ambos archivos

## Análisis exploratorio (cap. 3)

**A.11. AutoViz descarga sola la coleccion 'popular' de NLTK (~440 MB en ~/nltk_data) la primera vez que corre** (2026-11-20)

- Impacto: Descarga grande no avisada; en una maquina sin internet o con poco disco AutoViz falla o tarda
- Causa: AutoViz usa NLTK/textblob para las nubes de palabras de las columnas de texto
- Decisión: Se deja asi (ya esta bajado); avisar al grupo que la primera corrida tarda y ocupa espacio
- Evidencia: Salida de la celda de AutoViz en 01_eda.ipynb

**A.12. AutoViz con verbose=1 no guarda ningun grafico ni los muestra al correr el notebook con nbconvert** (2026-11-20)

- Impacto: No quedaban graficos para el informe
- Causa: AutoViz solo crea la carpeta y guarda los archivos con verbose=2 (codigo de AutoViz_Class.py)
- Decisión: Usar verbose=2 con chart_format='png' y save_plot_dir='../informe/eda/autoviz' y mostrarlos despues con IPython.display
- Evidencia: informe/eda/autoviz (7 png)

**A.13. ydata-profiling: falla la correlacion 'auto' (putmask: first argument must be an array) y avisa que la libreria esta deprecada** (2026-11-20)

- Impacto: El reporte salia sin matriz de correlaciones
- Causa: Incompatibilidad de la correlacion auto con las columnas mixtas del dataset
- Decisión: Desactivar 'auto' y pedir Spearman y Cramer's V a mano; mantener ydata-profiling 4.18.4 porque es la vista en clase
- Evidencia: Warning en la celda de ProfileReport

**A.14. El sueldo neto tiene errores de carga: 7 valores < $10.000, 28 con un cero de menos (neto ~0,08 x bruto), 44 con neto > 2 x bruto (cero de mas o anual), maximo $653 M** (2026-11-20)

- Impacto: Asimetria 44; el MAE y el modelo quedarian dominados por errores de tipeo
- Causa: El formulario valida el bruto (200.000 a 20.000.000) pero no el neto
- Decisión: Para limpieza: usar el cociente neto/bruto para detectar errores (ver propuesta en 02_limpieza)
- Evidencia: Celdas de sueldos absurdos en 01_eda.ipynb

**A.15. Roles muy fragmentados: 105 valores distintos, 77 con menos de 10 respuestas y 94 de 173 combinaciones rol x seniority con menos de 5** (2026-11-20)

- Impacto: La linea base por mediana de rol y seniority es inestable en grupos chicos y el modelo no aprende roles raros
- Causa: trabajo_de admite texto libre ('Otro')
- Decisión: Agrupar los roles con menos de 10 respuestas en 'Otros' y calcular la linea base con un minimo de casos por grupo
- Evidencia: Celdas de roles en 01_eda.ipynb

**A.16. Datos imposibles en otras columnas: edades 99, 666 y 999, hasta 2.500 personas a cargo, 1 fila duplicada exacta, valor del dolar 0 o 4.700.000** (2026-11-20)

- Impacto: Ruido en variables que entran al modelo
- Causa: Respuestas troll o de prueba
- Decisión: Edad fuera de 16-80 a nulo, borrar el duplicado exacto, recortar personas a cargo
- Evidencia: Celdas de variables numericas en 01_eda.ipynb

## Limpieza (cap. 4)

**A.17. Sueldos netos incoherentes con el bruto (cero de mas o de menos, otra unidad, anual)** (2026-11-20)

- Impacto: 152 filas con neto fuera de 0,4-1,1 del bruto
- Causa: El formulario no valida el neto
- Decisión: Borrar (no corregir) las filas con neto/bruto fuera de 0,4-1,1: no se puede saber con seguridad cual fue el error
- Evidencia: Embudo en 02_limpieza.ipynb y data/processed/embudo_limpieza.csv

**A.18. Quedan netos muy bajos para un full-time (ej. Manager Senior con $210.000)** (2026-11-20)

- Impacto: 15 filas
- Causa: Errores de carga que pasan el filtro neto/bruto porque el bruto tambien esta mal
- Decisión: Piso de $500.000 (aprox. un tercio de la mediana Junior)
- Evidencia: 02_limpieza.ipynb

**A.19. Part-time cobran la mitad y son pocos (201)** (2026-11-20)

- Impacto: Mezclarlos ensucia el modelo de sueldo full-time
- Causa: Distinta jornada
- Decisión: Quedarse solo con Full-Time; la calculadora es para jornada completa
- Evidencia: 02_limpieza.ipynb

**A.20. El sueldo bruto permite deducir el neto casi directo (fuga de informacion)** (2026-11-20)

- Impacto: El modelo daria un error irreal si se usa el bruto como variable
- Causa: El bruto y el neto son dos versiones del mismo dato
- Decisión: Sacar el bruto y _sal del dataset limpio (el bruto solo se usa para filtrar)
- Evidencia: 02_limpieza.ipynb

**A.21. Faltantes no aleatorios en secciones opcionales (estudios 64%, guardias 76%)** (2026-11-20)

- Impacto: Imputar inventaria datos de quien eligio no contestar
- Causa: La encuesta permite terminar antes
- Decisión: Categoria propia 'No respondió'; pagos_en_dolares vacio = 'No' (coincide con sueldo_dolarizado False)
- Evidencia: 02_limpieza.ipynb

**A.22. Roles en texto libre con muy pocas respuestas** (2026-11-20)

- Impacto: 71 roles con < 10 respuestas (121 personas)
- Causa: La opcion 'Otro' del formulario es texto libre
- Decisión: Agrupar en 'Otros' (quedan 28 roles); no se mapea texto libre a mano
- Evidencia: 02_limpieza.ipynb

## Ingeniería de características (cap. 5)

**A.23. AutoFeat no estaba instalado ni en requirements.txt** (2026-11-20)

- Impacto: No se podia hacer la comparacion pedida en el paso 4
- Causa: No se habia previsto en la preparacion
- Decisión: Instalar autofeat==2.1.3 (agrega Pint, sympy, mpmath, flexcache, flexparser; no cambia numpy/pandas/scikit-learn) y sumarlo a mano al final de requirements.txt
- Evidencia: pip install --dry-run antes de instalar

**A.24. Al separar las listas por coma aparecen opciones falsas ('etc)', 'Naranja X')** (2026-11-20)

- Impacto: Columnas de tecnologias y beneficios incorrectas
- Causa: Algunas opciones tienen comas dentro de un parentesis (ej. 'Microsoft Azure (Tables, CosmosDB, SQL, etc)')
- Decisión: Separar solo por comas fuera de parentesis con la regex ,\s*(?![^()]*\))
- Evidencia: Celda de ejemplo en 03_features.ipynb

**A.25. Con las variables de AutoFeat el Ridge daba un MAE del orden de 10^40** (2026-11-20)

- Impacto: La comparacion AutoFeat vs. variables a mano no servia
- Causa: AutoFeat genera variables de magnitudes enormes (edad^3 x dias^3) y sin estandarizar el modelo lineal queda mal condicionado
- Decisión: Usar StandardScaler + RidgeCV para todos los conjuntos; con eso AutoFeat da MAE $1,26 M
- Evidencia: Primera corrida de 03_features.ipynb

**A.26. AutoFeat apenas mejora a las numericas (MAE $1,32 M -> $1,26 M), empata con la linea base y elige distinta cantidad de variables en cada corrida** (2026-11-20)

- Impacto: Agregar sus variables no aporta y complica explicar el modelo
- Causa: Solo combina numericas; la informacion fuerte esta en las categorias
- Decisión: No usar las variables de AutoFeat en el dataset para AutoML; las variables a mano dan MAE $1,00 M (20% mejor que la linea base)
- Evidencia: data/processed/comparacion_autofeat.csv

## Selección y evaluación del modelo con AutoML (cap. 6 y 7)

**A.27. PyCaret setup(log_experiment=True) falla: AttributeError 'ThreadLocalVariable' object has no attribute 'copy'** (2026-11-20)

- Impacto: No se pueden registrar los experimentos en MLflow como se vio en clase
- Causa: PyCaret 3.3.2 usa _active_run_stack de MLflow como lista; desde MLflow 2.14 es un ThreadLocalVariable (requirements tenia mlflow 3.18)
- Decisión: Primero se probo mlflow 2.22.2 (seguia fallando); se bajo a mlflow==2.13.2 y anda. Se sacaron mlflow-skinny, mlflow-tracing y opentelemetry-proto (quedaban colgados y chocaban con protobuf) y se actualizo requirements.txt a mano
- Evidencia: Traceback en pycaret/loggers/mlflow_logger.py linea 33

**A.28. Bajar mlflow arrastro otras versiones (packaging 24.2, protobuf 4.25.9, pyarrow 15.0.2, pytz 2024.2, cachetools 5.5.2, importlib_metadata 7.2.1, gunicorn 22.0.0)** (2026-11-20)

- Impacto: Riesgo de romper otras librerias
- Causa: Dependencias de mlflow 2.13
- Decisión: Probar todos los imports (pycaret, flaml, ydata_profiling, autoviz, shap, gradio, autofeat), pip check y pip install --dry-run -r requirements.txt: sin conflictos
- Evidencia: Salida de pip check

**A.29. transform_target=True de PyCaret falla con el sueldo en pesos: scipy BracketError en Yeo-Johnson** (2026-11-20)

- Impacto: No se puede transformar el objetivo asimetrico
- Causa: Valores de millones hacen desbordar la optimizacion de Yeo-Johnson
- Decisión: Trabajar con el sueldo en millones de pesos (sueldo_neto_millones); con eso funciona
- Evidencia: Traceback de sklearn/preprocessing/_data.py

**A.30. LightGBM: 'Do not support special JSON characters in feature name'** (2026-11-20)

- Impacto: compare_models no puede entrenar LightGBM
- Causa: El one-hot de tenes_guardias crea columnas con coma ('Sí, pasiva')
- Decisión: Reemplazar ', ' por ' - ' en tenes_guardias antes del setup
- Evidencia: Prueba con 800 filas

**A.31. Genero como variable del modelo** (2026-11-20)

- Impacto: Una calculadora que usa el genero ofreceria menos sueldo a mujeres (reproduce la brecha)
- Causa: Decision etica
- Decisión: Sacar genero del modelo; se guarda aparte para medir la brecha y si el modelo la reproduce por otras variables (paso 6)
- Evidencia: 04_automl.ipynb

**A.32. La primera corrida de 04_automl.ipynb se corto: el kernel de Linux se quedo sin memoria (Out of memory) y mato procesos** (2026-11-20)

- Impacto: Se perdio la corrida y se cerro la aplicacion que estaba abierta
- Causa: compare_models con n_jobs=-1 entrena en paralelo en los 12 nucleos y la maquina tiene ~6 GB de RAM sin swap
- Decisión: Usar n_jobs=2 en setup de PyCaret y en FLAML; correr el notebook con un tope de memoria (systemd-run --user --scope -p MemoryMax=3G) para que si se pasa muera solo el notebook
- Evidencia: journalctl -k: Out of memory: Killed process

**A.33. tune_model no mejoro a LightGBM (MAE CV 0,94 tuneado vs 0,89 original)** (2026-11-20)

- Impacto: El tuning no aporta
- Causa: Los parametros por defecto de LightGBM ya andan bien con ~3.500 filas; la busqueda aleatoria de 25 combinaciones no encontro algo mejor
- Decisión: choose_better=True: PyCaret devuelve el modelo original
- Evidencia: Salida de tune_model en 04_automl.ipynb

**A.34. FLAML (XGBoost) sobreajusta: MAE train $18 mil vs test $925 mil** (2026-11-20)

- Impacto: Un modelo que memoriza es riesgoso para datos nuevos (y para el drift)
- Causa: FLAML eligio 3.477 arboles optimizando solo el MAE de validacion
- Decisión: Elegir el LightGBM de PyCaret (MAE test $943 mil, train $577 mil): error casi igual, menos sobreajuste y 6 veces mas rapido
- Evidencia: data/processed/comparacion_modelos.csv

## Explicación del modelo y sesgos (cap. 8 y 9)

**A.35. El modelo guardado (finalize_model) esta reentrenado con train + test** (2026-11-20)

- Impacto: Explicarlo o medir su error sobre test daria resultados optimistas
- Causa: finalize_model usa todos los datos
- Decisión: Para SHAP y el analisis por grupos se reentrena el mismo LightGBM solo con train (mismo setup)
- Evidencia: 05_explicabilidad.ipynb

**A.36. Los valores SHAP estan en la escala transformada del sueldo (Yeo-Johnson) y no en pesos** (2026-11-20)

- Impacto: No se puede decir 'esta variable suma X pesos'
- Causa: transform_target=True: el LightGBM aprende sobre el sueldo transformado
- Decisión: Usar SHAP solo para ordenar variables y ver la direccion del efecto; aclararlo en el informe
- Evidencia: Grafico SHAP summary en informe/explicabilidad

**A.37. El modelo reproduce la brecha de genero sin usar el genero (predice -14% para mujeres vs -17% real en test)** (2026-11-20)

- Impacto: Sacar el genero no alcanza para un modelo justo
- Causa: Las mujeres de la encuesta tienen otros roles, seniority y menos cobro en dolares, y el modelo lo aprende
- Decisión: Documentarlo en el informe; la brecha a igual perfil es -4% a -7% (regresion: IC 95% -10% a -4%); la calculadora no usa genero para que dos perfiles iguales tengan la misma prediccion
- Evidencia: 05_explicabilidad.ipynb

**A.38. La encuesta no es representativa (51% CABA, 78% hombres, 34% developers)** (2026-11-20)

- Impacto: Los resultados describen a quienes responden Sysarmy, no al mercado IT
- Causa: Encuesta voluntaria
- Decisión: Decirlo en el informe; medir el error por grupo: el error relativo es parecido entre regiones y es mayor en quienes cobran en dolares y en managers
- Evidencia: 05_explicabilidad.ipynb

## Producción y drift (cap. 10 y 11)

**A.39. Evidently no se puede instalar en tp_sueldos: sube protobuf a 7 y baja plotly, rompiendo MLflow 2.13** (2026-11-20)

- Impacto: No se puede usar la libreria de drift vista en clase en el mismo entorno
- Causa: Conflicto de dependencias entre Evidently 0.7 y MLflow 2.13 (requerido por PyCaret 3.3.2)
- Decisión: Medir el drift a mano con scipy: KS para numericas, PSI y chi2 para categoricas (es lo que calcula Evidently por dentro)
- Evidencia: pip install --dry-run evidently

**A.40. El formulario cambio la lista de roles entre ediciones (UX Designer -> UX/UI Designer, DBA (Database Administrator) -> DBA; nuevos Product Owner, HRBP, AI Engineer; desaparece VP / C-Level)** (2026-11-20)

- Impacto: El rol aparecia con drift fuerte (PSI 0,31) sin que cambie la poblacion; en produccion las categorias nuevas caen en 'Otros' sin dar error
- Causa: Drift de esquema: cambian las opciones de la encuesta
- Decisión: Mapear los dos renombres; el resto va a 'Otros'. Con el mapeo el PSI baja a 0,15 (moderado)
- Evidencia: Comparacion de value_counts de trabajo_de entre ediciones

**A.41. Al reconstruir 2026.1 con la funcion de 06_drift salian 2 filas distintas (leng_python, db_oracle)** (2026-11-20)

- Impacto: La limpieza de 2025.2 no seria igual a la de 2026.1
- Causa: En 03 se compara el texto exacto de la opcion y en 06 el nombre normalizado ('python' en minuscula escrito a mano)
- Decisión: Guardar el texto exacto de cada opcion y compararlo igual que en 03; se verifica con assert que 2026.1 reconstruido es identico
- Evidencia: 06_drift.ipynb

**A.42. PyCaret: setup sin test_data separa 30% para holdout y entrena con menos datos; con test_data de otra edicion da 'duplicate indices' y con index=False devuelve las predicciones con otro indice** (2026-11-20)

- Impacto: MAE distinto al del paso 5 y MAPE mal calculado (pandas alinea por indice)
- Causa: Comportamiento de PyCaret al juntar train y test
- Decisión: Pasar test_data e index=False, y alinear las predicciones por posicion
- Evidencia: 06_drift.ipynb

**A.43. El modelo entrenado con 2025.2 subestima 2026.1 un 13% (MAE $0,99 M vs $0,94 M)** (2026-11-20)

- Impacto: El modelo pierde vigencia de una edicion a la otra
- Causa: Inflacion: la mediana subio 15% entre ediciones; las demas variables casi no cambian (86 de 87 con PSI < 0,1)
- Decisión: Ajustar por el aumento de la mediana (x1,148) recupera el error ($0,90 M); para mantener la calculadora reajustar por cada edicion y reentrenar si cambia el formulario
- Evidencia: informe/drift/drift_modelo.csv

## Informe

**A.44. La bitacora no se podia leer: 24 de 45 lineas tenian mas de 8 columnas** (2026-11-20)

- Impacto: pandas no la leia (ParserError) y en Excel esas filas quedaban corridas de columna
- Causa: Habia ';' dentro de los textos (ej. 'pywin32/pywinpty con ; sys_platform') y el separador del archivo tambien es ';'
- Decisión: Reconstruir las columnas (los separadores reales no llevan espacio despues) y reescribir el archivo con el modulo csv, que pone comillas cuando un texto tiene ';'. De ahora en mas agregar filas con csv.writer o desde Excel, no a mano
- Evidencia: pd.read_csv(..., sep=';'): Expected 8 fields in line 5, saw 9

**A.45. No hay herramienta instalada para pasar el informe a PDF (sin pandoc, LibreOffice, Chrome ni reportlab)** (2026-11-20)

- Impacto: No se podia entregar en PDF sin instalar algo
- Causa: Ubuntu trae solo Firefox (snap)
- Decisión: Pasar el Markdown a HTML con la libreria markdown y imprimirlo con Firefox headless via geckodriver (informe/generar_pdf.py). Con CSS se evita que los graficos queden cortados entre paginas. El geckodriver de snap no se puede cerrar desde el script (Permission denied al mandarle la señal): queda corriendo hasta reiniciar o cerrarlo con sudo
- Evidencia: informe/informe.pdf
