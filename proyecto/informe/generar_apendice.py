"""Genera informe/apendice_problemas.md a partir de bitacora/bitacora_problemas.csv.

Correr de nuevo cada vez que se agregue algo a la bitácora (desde la raíz del repositorio):
    python proyecto/informe/generar_apendice.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
bitacora = pd.read_csv(RAIZ / "bitacora" / "bitacora_problemas.csv", sep=";").fillna("")

ETAPAS = {
    "0-Entorno": "Preparación del entorno",
    "0-Datos": "Obtención de los datos",
    "2-EDA": "Análisis exploratorio (cap. 3)",
    "3-Limpieza": "Limpieza (cap. 4)",
    "4-Variables": "Ingeniería de características (cap. 5)",
    "5-AutoML": "Selección y evaluación del modelo con AutoML (cap. 6 y 7)",
    "6-Explicabilidad": "Explicación del modelo y sesgos (cap. 8 y 9)",
    "7-Drift": "Producción y drift (cap. 10 y 11)",
    "8-Informe": "Informe",
}

lineas = [
    "# Apéndice: problemas encontrados",
    "",
    "Registro de los problemas que aparecieron durante el trabajo, en el orden en que pasaron. "
    "Para cada uno se indica qué pasó, a qué afectó, por qué pasó y qué decidimos. "
    "La fuente es `bitacora/bitacora_problemas.csv`.",
    "",
    "| Etapa | Problemas |",
    "|---|---|",
]
for etapa, nombre in ETAPAS.items():
    lineas.append(f"| {nombre} | {(bitacora['etapa'] == etapa).sum()} |")
lineas += [f"| **Total** | **{len(bitacora)}** |", ""]

n = 0
for etapa, nombre in ETAPAS.items():
    grupo = bitacora[bitacora["etapa"] == etapa]
    if grupo.empty:
        continue
    lineas += [f"## {nombre}", ""]
    for _, fila in grupo.iterrows():
        n += 1
        lineas.append(f"**A.{n}. {fila['problema']}** ({fila['fecha']})")
        lineas.append("")
        lineas.append(f"- Impacto: {fila['impacto']}")
        lineas.append(f"- Causa: {fila['causa']}")
        lineas.append(f"- Decisión: {fila['decision']}")
        if fila["evidencia"]:
            lineas.append(f"- Evidencia: {fila['evidencia']}")
        lineas.append("")

sin_etapa = set(bitacora["etapa"]) - set(ETAPAS)
assert not sin_etapa, f"Etapas sin título en ETAPAS: {sin_etapa}"

salida = RAIZ / "informe" / "apendice_problemas.md"
salida.write_text("\n".join(lineas), encoding="utf-8")
print(f"{n} problemas -> {salida.relative_to(RAIZ)}")
