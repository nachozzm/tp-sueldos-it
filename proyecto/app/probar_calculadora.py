"""Prueba rápida de la calculadora sin abrir el navegador.

Uso, desde la raíz del repositorio:
    python proyecto/app/probar_calculadora.py

Calcula 5 perfiles de ejemplo y compara contra los valores que dio el modelo
en la máquina donde se entrenó. Si alguno se aleja más de un 10%, avisa.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import app  # noqa: E402  (carga el modelo y la configuración)

CABA = "Ciudad Autónoma de Buenos Aires"
STAFF = "Staff (planta permanente)"
HIBRIDO = "Híbrido (presencial y remoto)"

# nombre: (entradas de la calculadora, sueldo esperado en pesos)
CASOS = {
    "Developer Junior, CABA, cobra en pesos": (
        (CABA, "Developer", "Junior", 1, 23, STAFF, "No", HIBRIDO, "De 51 a 100 personas", 0, "No",
         ["Javascript", "HTML"]), 1_233_759),
    "Developer Semi-Senior (valores por defecto)": (
        (CABA, "Developer", "Semi-Senior", 5, 30, STAFF, "No", HIBRIDO, "De 201 a 500 personas", 0, "No",
         []), 2_164_455),
    "Developer Senior, CABA, cobra en pesos": (
        (CABA, "Developer", "Senior", 10, 35, STAFF, "No", "100% remoto", "De 201 a 500 personas", 0, "No",
         ["Python", "Amazon Web Services"]), 2_894_603),
    "Developer Senior, CABA, todo en dólares": (
        (CABA, "Developer", "Senior", 10, 35, "Contractor", "Cobro todo el salario en dólares", "100% remoto",
         "De 201 a 500 personas", 0, "No", ["Python", "Amazon Web Services"]), 5_035_021),
    "Manager Senior, Córdoba": (
        ("Córdoba", "Manager / Director", "Senior", 20, 45, STAFF, "No", HIBRIDO, "Más de 10000 personas", 10,
         "Un sueldo", []), 3_954_171),
}

errores = 0
for nombre, (entradas, esperado) in CASOS.items():
    texto = app.estimar(*entradas)
    obtenido = int(re.search(r"\$([\d.]+)", texto).group(1).replace(".", ""))
    dif = obtenido / esperado - 1
    ok = abs(dif) <= 0.10
    errores += not ok
    print(f"{'OK ' if ok else 'MAL'} {nombre:45s} ${obtenido:>11,}  (esperado ${esperado:,}, {dif:+.1%})")

print()
print("Todo OK" if errores == 0 else f"{errores} perfiles fuera de lo esperado: revisar versiones de librerías")
sys.exit(1 if errores else 0)
