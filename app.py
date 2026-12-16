import streamlit as st
import pandas as pd
import os
from datetime import date
from fpdf import FPDF
import io

# Configuración inicial de la página
st.set_page_config(page_title="Protocolo Transformadores - SVF", layout="wide")

st.title("Protocolo de Medición - Inspección y Diagnóstico de Transformador")
st.markdown("---")

ARCHIVO_CSV = "registros_transformadores.csv"
CARPETA_FOTOS = "fotos_equipo"

# Crear carpeta local para almacenar fotografías si no existe
if not os.path.exists(CARPETA_FOTOS):
    os.makedirs(CARPETA_FOTOS)

with st.form("form_transformador"):
    
    # 1. IDENTIFICACIÓN Y CONDICIONES AMBIENTALES
    st.subheader("1. Identificación y Condiciones del Equipo")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        n_protocolo = st.text_input("N° Protocolo", placeholder="Ej: 479")
        cliente = st.text_input("Cliente", placeholder="Ej: DP WORLD LIRQUEN S.A.")
    with col2:
        id_equipo = st.text_input("ID del Equipo", placeholder="Ej: Transformador N°14")
        n_serie = st.text_input("N° de Serie", placeholder="Ej: 27693")
    with col3:
        fecha_inspeccion = st.date_input("Fecha de Inspección", value=date.today())
        temp_ambiente = st.text_input("Temp. Ambiente (°C)", value="20.0")
    with col4:
        humedad = st.text_input("Humedad (%)", value="50.0")
        temp_liquido = st.text_input("Temp. Líquido (°C)", value="30.0")

    nivel_liquido = st.selectbox("Nivel de Líquido", ["Normal", "Bajo", "Alto", "No Aplica"])
    
    # Carga múltiple de fotografías (hasta 10 archivos)
    fotos_equipo = st.file_uploader(
        "Registro Fotográfico (Máx. 10 fotos)", 
        type=["jpg", "jpeg", "png"], 
        accept_multiple_files=True
    )
    
    st.markdown("---")

    # 2. PRUEBAS ELÉCTRICAS
    st.subheader("2. Pruebas Eléctricas")

    # Razón de Transformación (TTR)
    st.markdown("**Razón de Transformación (TTR)**")
    ttr_c1, ttr_c2, ttr_c3, ttr_c4 = st.columns(4)
    with ttr_c1:
        tap_ttr = st.selectbox("TAP medido (TTR)", [1, 2, 3, 4, 5])
    with ttr_c2:
        ttr_h1_h3 = st.text_input("H1-H3 / X1-X0", value="0.000")
    with ttr_c3:
        ttr_h2_h1 = st.text_input("H2-H1 / X2-X0", value="0.000")
    with ttr_c4:
        ttr_h3_h2 = st.text_input("H3-H2 / X3-X0", value="0.000")

    # Resistencia de los Enrollados (Microhmetro)
    st.markdown("**Resistencia de los Enrollados (Microhmetro)**")
    res_at_c1, res_at_c2, res_at_c3, res_at_c4 = st.columns(4)
    with res_at_c1:
        tap_res = st.selectbox("TAP medido (Resistencia AT)", [1, 2, 3, 4, 5])
    with res_at_c2:
        res_h1_h3 = st.text_input("AT: H1-H3 (Ω)", value="0.000")
    with res_at_c3:
        res_h2_h1 = st.text_input("AT: H2-H1 (Ω)", value="0.000")
    with res_at_c4:
        res_h3_h2 = st.text_input("AT: H3-H2 (Ω)", value="0.000")

    res_bt_c1, res_bt_c2, res_bt_c3 = st.columns(3)
    with res_bt_c1:
        res_x1_x0 = st.text_input("BT (400 V): X1-X0 (mΩ)", value="0.000")
    with res_bt_c2:
        res_x2_x0 = st.text_input("BT (400 V): X2-X0 (mΩ)", value="0.000")
    with res_bt_c3:
        res_x3_x0 = st.text_input("BT (400 V): X3-X0 (mΩ)", value="0.000")

    # Aislación (Megohmetro / Test DAR)
    st.markdown("**Aislación (Megohmetro - Test DAR)**")
    ais_c1, ais_c2, ais_c3 = st.columns(3)
    with ais_c1:
        st.caption("AT - BT (5 kV)")
        ais_at_bt_final = st.text_input("Final 60s AT-BT (GΩ)", value="0.00")
        dar_at_bt = st.text_input("DAR AT-BT (≥ 1)", value="0.00")
    with ais_c2:
        st.caption("AT - M (5 kV)")
        ais_at_m_final = st.text_input("Final 60s AT-M (GΩ)", value="0.00")
        dar_at_m = st.text_input("DAR AT-M (≥ 1)", value="0.00")
    with ais_c3:
        st.caption("BT - M (500 V)")
        ais_bt_m_final = st.text_input("Final 60s BT-M (GΩ)", value="0.00")
        dar_bt_m = st.text_input("DAR BT-M (≥ 1)", value="0.00")

    # Mantenimiento Predictivo (Análisis de Aceite)
    st.markdown("**Análisis de Aceite (Mantenimiento Predictivo)**")
    pred_c1, pred_c2 = st.columns(2)
    with pred_c1:
        rigidez_dielectrica = st.text_input("Rigidez Dieléctrica (kV)", value="50")
        acidez = st.text_input("Índice de Acidez (mg KOH/g)", value="0.05")
    with pred_c2:
        humedad_ppm = st.text_input("Humedad en Aceite (ppm)", value="15")
        estado_aceite = st.selectbox("Diagnóstico Aceite", ["Apto", "Aceptable", "Crítico"])

    st.markdown("---")

    # 3. INSPECCIÓN VISUAL
    st.subheader("3. Inspección Visual")
    insp_c1, insp_c2 = st.columns(2)
    with insp_c1:
        pintura = st.radio("Pintura", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        empaquetaduras = st.radio("Empaquetaduras", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        aisladores_at = st.radio("Aisladores AT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        aisladores_bt = st.radio("Aisladores BT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
    with insp_c2:
        valvula = st.radio("Válvula de Drenaje", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        prensas = st.radio("Prensas AT/BT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        copetes = st.radio("Copetes AT/BT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        indicador_nivel = st.radio("Indicador de Nivel", ["Buen Estado", "Regular", "Malo"], horizontal=True)

    st.markdown("---")

    # 4. OBSERVACIONES GENERALES
    st.subheader("4. Observaciones Generales")
    observaciones = st.text_area("Detalle de hallazgos y recomendaciones:", height=100)

    enviado = st.form_submit_button("Guardar Registro")

# Procesamiento y guardado de datos al enviar el formulario
if enviado:
    lista_rutas_fotos = []
    
    # Guardar hasta un máximo de 10 fotografías en disco
    for i, archivo_foto in enumerate(fotos_equipo[:10]):
        ruta_foto = os.path.join(CARPETA_FOTOS, f"protocolo_{n_protocolo}_foto_{i+1}.jpg")
        with open(ruta_foto, "wb") as f:
            f.write(archivo_foto.getbuffer())
        lista_rutas_fotos.append(ruta_foto)

    nuevo_registro = {
        "N° Protocolo": n_protocolo,
        "Fecha": str(fecha_inspeccion),
        "Cliente": cliente,
        "ID Equipo": id_equipo,
        "N° Serie": n_serie,
        "Temp. Amb (°C)": temp_ambiente,
        "Humedad (%)": humedad,
        "Temp. Líquido (°C)": temp_liquido,
        "Nivel Líquido": nivel_liquido,
        "Fotos Guardadas": ", ".join(lista_rutas_fotos),
        "TAP TTR": tap_ttr,
        "TTR H1-H3": ttr_h1_h3,
        "TTR H2-H1": ttr_h2_h1,
        "TTR H3-H2": ttr_h3_h2,
        "TAP Res. AT": tap_res,
        "Res AT H1-H3 (Ω)": res_h1_h3,
        "Res AT H2-H1 (Ω)": res_h2_h1,
        "Res AT H3-H2 (Ω)": res_h3_h2,
        "Res BT X1-X0 (mΩ)": res_x1_x0,
        "Res BT X2-X0 (mΩ)": res_x2_x0,
        "Res BT X3-X0 (mΩ)": res_x3_x0,
        "Aisl. AT-BT (GΩ)": ais_at_bt_final,
        "DAR AT-BT": dar_at_bt,
        "Aisl. AT-M (GΩ)": ais_at_m_final,
        "DAR AT-M": dar_at_m,
        "Aisl. BT-M (GΩ)": ais_bt_m_final,
        "DAR BT-M": dar_bt_m,
        "Rigidez Dieléctrica (kV)": rigidez_dielectrica,
        "Acidez (mg KOH/g)": acidez,
        "Humedad Aceite (ppm)": humedad_ppm,
        "Diagnóstico Aceite": estado_aceite,
        "Pintura": pintura,
        "Empaquetaduras": empaquetaduras,
        "Aisladores AT": aisladores_at,
        "Aisladores BT": aisladores_bt,
        "Válvula Drenaje": valvula,
        "Prensas AT/BT": prensas,
        "Copetes AT/BT": copetes,
        "Indicador Nivel": indicador_nivel,
        "Observaciones": observaciones
    }

    df_nuevo = pd.DataFrame([nuevo_registro])

    if os.path.exists(ARCHIVO_CSV):
        df_nuevo.to_csv(ARCHIVO_CSV, mode="a", header=False, index=False, encoding="utf-8-sig")
    else:
        df_nuevo.to_csv(ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig")

    st.success(f"Registro del protocolo N° {n_protocolo} guardado exitosamente.")

# VISTA HISTÓRICA Y EXPORTACIÓN A EXCEL / PDF
if os.path.exists(ARCHIVO_CSV):
    st.markdown("---")
    st.subheader("Registros Guardados")
    df_historial = pd.read_csv(ARCHIVO_CSV)
    st.dataframe(df_historial, use_container_width=True)

    col_btn1, col_btn2 = st.columns(2)
    
    with col_btn1:
        st.download_button(
            label="Descargar registros en Excel (.csv)",
            data=df_historial.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
            file_name="registros_svf.csv",
            mime="text/csv"
        )
        
    with col_btn2:
        # Generar PDF en memoria
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        titulo_pdf = "Protocolo de Inspección - SVF Ingeniería".encode("latin-1", "replace").decode("latin-1")
        pdf.cell(200, 10, txt=titulo_pdf, ln=True, align="C")
        pdf.ln(10)
        
        ultimo_registro = df_historial.iloc[-1]
        for col_name, valor in ultimo_registro.items():
            texto_linea = f"{col_name}: {valor}".replace("Ω", "Ohm").encode("latin-1", "replace").decode("latin-1")
            pdf.cell(200, 8, txt=texto_linea, ln=True)
            
        pdf_bytes = pdf.output(dest='S').encode('latin-1', 'replace')
        
        st.download_button(
            label="Descargar último registro en PDF",
            data=io.BytesIO(pdf_bytes),
            file_name=f"protocolo_{ultimo_registro['N° Protocolo']}.pdf",
            mime="application/pdf"
        )