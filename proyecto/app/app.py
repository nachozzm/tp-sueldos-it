"""Calculadora de sueldo neto IT (encuesta Sysarmy 2026.1).

Uso, desde la raíz del repositorio:
    conda activate tp_sueldos
    python proyecto/app/app.py
y abrir http://127.0.0.1:7860
"""
import json
from pathlib import Path

import gradio as gr
import pandas as pd
from pycaret.regression import load_model, predict_model

# Rutas relativas a este archivo (funciona desde cualquier carpeta)
CARPETA_MODELOS = Path(__file__).resolve().parent.parent / "models"
modelo = load_model(str(CARPETA_MODELOS / "pycaret_sueldos"), verbose=False)
config = json.loads((CARPETA_MODELOS / "calculadora.json").read_text(encoding="utf-8"))

PERFIL_BASE = config["perfil_base"]
OPCIONES = config["opciones"]
TECNOLOGIAS = OPCIONES["tecnologias"]                    # columna -> texto
TEXTO_A_COLUMNA = {texto: col for col, texto in TECNOLOGIAS.items()}
Q25, Q75 = config["rango"]["q25"], config["rango"]["q75"]

# Días en la oficina según la modalidad (la calculadora no lo pregunta)
DIAS_OFICINA = {"100% remoto": 0, "Híbrido (presencial y remoto)": 2, "100% presencial": 5}


def pesos(millones):
    return "$" + f"{millones * 1e6:,.0f}".replace(",", ".")


def armar_perfil(provincia, rol, seniority, experiencia, edad, contrato, dolares, modalidad,
                 tamano, a_cargo, bono, tecnologias):
    perfil = dict(PERFIL_BASE)
    perfil.update({
        "provincia": provincia,
        "trabajo_de": rol,
        "seniority": seniority,
        "anos_de_experiencia": experiencia,
        "antiguedad_en_la_empresa_actual": min(PERFIL_BASE["antiguedad_en_la_empresa_actual"], experiencia),
        "anos_en_el_puesto_actual": min(PERFIL_BASE["anos_en_el_puesto_actual"], experiencia),
        "tengo_edad": edad,
        "tipo_de_contrato": contrato,
        "pagos_en_dolares": dolares,
        "cobra_en_dolares": int(dolares in ["Cobro todo el salario en dólares",
                                            "Cobro parte del salario en dólares"]),
        "modalidad_de_trabajo": modalidad,
        "si_trabajas_bajo_un_esquema_hibrido_cuantos_dias_a_la_semana_vas_a_la_oficina": DIAS_OFICINA[modalidad],
        "tamano_empresa": OPCIONES["tamano_empresa"].index(tamano) + 1,
        "cuantas_personas_tenes_a_cargo": a_cargo,
        "recibis_algun_tipo_de_bono": bono,
    })
    for texto in tecnologias or []:
        perfil[TEXTO_A_COLUMNA[texto]] = 1
    return pd.DataFrame([perfil])


def estimar(*entradas):
    perfil = armar_perfil(*entradas)
    pred = float(predict_model(modelo, data=perfil, verbose=False)["prediction_label"].iloc[0])
    return (f"## Sueldo neto estimado: {pesos(pred)}\n\n"
            f"Rango probable: **{pesos(pred * Q25)} a {pesos(pred * Q75)}**  \n"
            f"(la mitad de las personas con un perfil parecido cobra dentro de ese rango)\n\n"
            f"_Modelo LightGBM entrenado con la encuesta Sysarmy {config['edicion']}. "
            f"Error medio en test: {pesos(config['MAE_test_millones'])}. "
            f"Los sueldos de la encuesta pierden vigencia con la inflación._")


with gr.Blocks(title="Calculadora de sueldo IT") as demo:
    gr.Markdown("# Calculadora de sueldo neto IT (Argentina)\n"
                "Estimación a partir de la encuesta de sueldos de Sysarmy 2026.1 (jornada completa). "
                "No usa el género.")
    with gr.Row():
        with gr.Column():
            provincia = gr.Dropdown(OPCIONES["provincia"], value="Ciudad Autónoma de Buenos Aires", label="Provincia")
            rol = gr.Dropdown(OPCIONES["trabajo_de"], value="Developer", label="Rol")
            seniority = gr.Radio(OPCIONES["seniority"], value="Semi-Senior", label="Seniority")
            experiencia = gr.Slider(0, 40, value=5, step=1, label="Años de experiencia")
            edad = gr.Slider(18, 70, value=30, step=1, label="Edad")
            a_cargo = gr.Slider(0, 30, value=0, step=1, label="Personas a cargo")
        with gr.Column():
            contrato = gr.Dropdown(OPCIONES["tipo_de_contrato"], value="Staff (planta permanente)", label="Tipo de contrato")
            dolares = gr.Dropdown(OPCIONES["pagos_en_dolares"], value="No", label="¿Cobrás en dólares?")
            modalidad = gr.Dropdown(list(DIAS_OFICINA), value="Híbrido (presencial y remoto)", label="Modalidad")
            tamano = gr.Dropdown(OPCIONES["tamano_empresa"], value="De 201 a 500 personas", label="Tamaño de la empresa")
            bono = gr.Dropdown(OPCIONES["recibis_algun_tipo_de_bono"], value="No", label="Bono")
            tecnologias = gr.Dropdown(list(TEXTO_A_COLUMNA), multiselect=True, label="Tecnologías que usás")
    boton = gr.Button("Estimar", variant="primary")
    salida = gr.Markdown()
    boton.click(estimar,
                inputs=[provincia, rol, seniority, experiencia, edad, contrato, dolares, modalidad,
                        tamano, a_cargo, bono, tecnologias],
                outputs=salida)

if __name__ == "__main__":
    demo.launch()
