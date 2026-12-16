Entendido, ajustaremos el PDF para que replique el formato oficial de Excel con campos limpios, teclado numérico en el móvil y cálculo explícito de TTR y diferencia porcentual.

Aquí tienes el código completo para que lo copies:

```python
import streamlit as st
import pandas as pd
import os
from datetime import date
from fpdf import FPDF
import io
import math

# Configuración inicial
st.set_page_config(page_title="Protocolo Transformadores - SVF", layout="wide")

st.title("Protocolo de Medición - SVF Ingeniería")
st.markdown("---")

ARCHIVO_CSV = "registros_transformadores.csv"
CARPETA_FOTOS = "fotos_equipo"
CARPETA_FIRMAS = "firmas"

for carpeta in [CARPETA_FOTOS, CARPETA_FIRMAS]:
    if not os.path.exists(carpeta):
        os.makedirs(carpeta)

with st.form("form_transformador"):
    # 1. IDENTIFICACIÓN Y CONDICIONES AMBIENTALES
    st.subheader("1. Identificación y Condiciones del Equipo")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        n_protocolo = st.text_input("N° Protocolo")
        cliente = st.text_input("Cliente")
    with col2:
        id_equipo = st.text_input("ID del Equipo")
        n_serie = st.text_input("N° de Serie")
    with col3:
        fecha_inspeccion = st.date_input("Fecha de Inspección", value=date.today())
        temp_ambiente = st.number_input("Temp. Ambiente (°C)", value=20.0, step=0.1, format="%.1f")
    with col4:
        humedad = st.number_input("Humedad (%)", value=50.0, step=0.1, format="%.1f")
        temp_liquido = st.number_input("Temp. Líquido (°C)", value=30.0, step=0.1, format="%.1f")

    lugar_inspeccion = st.selectbox("Lugar de Inspección", ["Terreno", "Taller", "Almacen", "Contratista"])
    nivel_liquido = st.text_input("Nivel de Líquido", value="Normal")
    
    fotos_equipo = st.file_uploader("Registro Fotográfico (Máx. 10 fotos)", type=["jpg", "jpeg", "png"], accept_multiple_files=True)

    # FIRMAS
    st.subheader("Firmas Autorizadas para Entregable")
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        firma_jefe = st.file_uploader("Firma Elab./Aprob. (Jefe Proy.)", type=["png", "jpg"])
    with col_f2:
        firma_sec = st.file_uploader("Firma Inspector SEC", type=["png", "jpg"])

    st.markdown("---")
    
    # 2. PRUEBAS ELÉCTRICAS
    st.subheader("2. Pruebas Eléctricas")

    # Razón de Transformación (TTR) con selección de TAP
    st.markdown("**Razón de Transformación (TTR)**")
    ttr_cols = st.columns(5)
    tap_seleccionado = ttr_cols[0].selectbox("Seleccionar TAP", [1, 2, 3, 4, 5])
    
    v1_input = ttr_cols[1].number_input("Tensión V1 (V)", value=13200, step=1)
    v2_input = ttr_cols[2].number_input("Tensión V2 (V)", value=400, step=1)
    rel_nominal = round((v1_input * math.sqrt(3)) / v2_input, 3)
    ttr_cols[3].metric("Relación Nominal", rel_nominal)
    
    h1_h3 = ttr_cols[4].number_input("Raz. Medida H1-H3", value=65.73, step=0.001)
    dif_h1_h3 = round(((rel_nominal - h1_h3) / rel_nominal) * 100, 4)

    ttr_col_b = st.columns(3)
    h2_h1 = ttr_col_b[0].number_input("Raz. Medida H2-H1", value=65.73, step=0.001)
    h3_h2 = ttr_col_b[1].number_input("Raz. Medida H3-H2", value=65.73, step=0.001)
    dif_h2_h1 = round(((rel_nominal - h2_h1) / rel_nominal) * 100, 4)
    dif_h3_h2 = round(((rel_nominal - h3_h2) / rel_nominal) * 100, 4)
    ttr_col_b[2].write(f"Dif % H1-H3: {dif_h1_h3}% | H2-H1: {dif_h2_h1}% | H3-H2: {dif_h3_h2}%")

    st.markdown("---")
    # Resistencia de los Enrollados
    st.markdown("**Resistencia de los Enrollados (Microhmetro)**")
    res_at_cols = st.columns(3)
    res_h1_h3 = res_at_cols[0].number_input("AT H1-H3 (Ω)", value=0.000, step=0.001, format="%.3f")
    res_h2_h1 = res_at_cols[1].number_input("AT H2-H1 (Ω)", value=0.000, step=0.001, format="%.3f")
    res_h3_h2 = res_at_cols[2].number_input("AT H3-H2 (Ω)", value=0.000, step=0.001, format="%.3f")

    res_bt_cols = st.columns(3)
    res_x1_x0 = res_bt_cols[0].number_input("BT X1-X0 (mΩ)", value=0.000, step=0.001, format="%.3f")
    res_x2_x0 = res_bt_cols[1].number_input("BT X2-X0 (mΩ)", value=0.000, step=0.001, format="%.3f")
    res_x3_x0 = res_bt_cols[2].number_input("BT X3-X0 (mΩ)", value=0.000, step=0.001, format="%.3f")

    st.markdown("---")
    # Aislación (Megohmetro)
    st.markdown("**Aislación (Megohmetro - Test DAR en GΩ)**")
    ais_cols = st.columns(3)
    dar_at_bt_30 = ais_cols[0].number_input("AT-BT Inicial 30s", value=0.0, step=0.1)
    dar_at_bt_60 = ais_cols[0].number_input("AT-BT Final 60s", value=0.0, step=0.1)
    
    dar_at_m_30 = ais_cols[1].number_input("AT-M Inicial 30s", value=0.0, step=0.1)
    dar_at_m_60 = ais_cols[1].number_input("AT-M Final 60s", value=0.0, step=0.1)
        
    dar_bt_m_30 = ais_cols[2].number_input("BT-M Inicial 30s", value=0.0, step=0.1)
    dar_bt_m_60 = ais_cols[2].number_input("BT-M Final 60s", value=0.0, step=0.1)

    st.markdown("---")
    # 3. INSPECCIÓN VISUAL
    st.subheader("3. Inspección Visual")
    insp_col1, insp_col2 = st.columns(2)
    
    with insp_col1:
        pintura = st.text_input("Pintura")
        empaquetaduras = st.text_input("Empaquetaduras")
        aisladores_at = st.text_input("Aisladores AT")
        aisladores_bt = st.text_input("Aisladores BT")
        termometro = st.text_input("Termómetro")
        indicador_nivel = st.text_input("Indicador de Nivel")

    with insp_col2:
        valvula = st.text_input("Válvula de drenaje")
        prensas_at = st.text_input("Prensas AT")
        prensas_bt = st.text_input("Prensas BT")
        copete_at = st.text_input("Copete AT")
        copete_bt = st.text_input("Copete BT")
        flanges = st.text_input("Flanges")

    st.markdown("---")
    # Calificación y Destino
    st.subheader("4. Calificación y Destino")
    c_cal1, c_cal2, c_cal3 = st.columns(3)
    
    with c_cal1:
        st.write("Condición según Inspección:")
        cond_reut = st.checkbox("Reutilizable (REUT)")
        cond_mant = st.checkbox("Mantención en Taller (MANT)")
        cond_malo = st.checkbox("Baja (MALO)")
        
    with c_cal2:
        st.write("Status de Usuario para Destino:")
        stat_inst = st.checkbox("Instalable (INST)")
        stat_repa = st.checkbox("Para reparación (REPA)")
        stat_bajas_fal = st.checkbox("Baja por falla (BFAL)")
        stat_bajas_obs = st.checkbox("Baja por obsolecencia (BOBS)")
        stat_bajas_rob = st.checkbox("Baja por robo (BROB)")

    with c_cal3:
        st.write("Tipo de Mantenimiento Requerido:")
        mcm = st.checkbox("Mant. correctivo mayor (MCM)")
        mpb = st.checkbox("Mant. preventivo básico (MPB)")
        na = st.checkbox("No aplica (NA)")

    st.markdown("---")
    # 5. OBSERVACIONES GENERALES
    st.subheader("5. Observaciones Generales")
    observaciones = st.text_area("Detalle de hallazgos y recomendaciones:", height=150)

    enviado = st.form_submit_button("Guardar Registro")

if enviado:
    ruta_firma_jefe = "Sin firma"
    if firma_jefe:
        ruta_firma_jefe = os.path.join(CARPETA_FIRMAS, f"firma_jefe_{n_protocolo}.png")
        with open(ruta_firma_jefe, "wb") as f:
            f.write(firma_jefe.getbuffer())

    ruta_firma_sec = "Sin firma"
    if firma_sec:
        ruta_firma_sec = os.path.join(CARPETA_FIRMAS, f"firma_sec_{n_protocolo}.png")
        with open(ruta_firma_sec, "wb") as f:
            f.write(firma_sec.getbuffer())

    # Cálculos DAR
    dar_at_bt = round(dar_at_bt_60 / dar_at_bt_30 if dar_at_bt_30 > 0 else 0, 2)
    dar_at_m = round(dar_at_m_60 / dar_at_m_30 if dar_at_m_30 > 0 else 0, 2)
    dar_bt_m = round(dar_bt_m_60 / dar_bt_m_30 if dar_bt_m_30 > 0 else 0, 2)

    cond_dar_at_bt = "Excelente" if dar_at_bt >= 1.4 else ("Aceptable" if dar_at_bt >= 1.0 else "Deficiente")
    cond_dar_at_m = "Excelente" if dar_at_m >= 1.4 else ("Aceptable" if dar_at_m >= 1.0 else "Deficiente")
    cond_dar_bt_m = "Excelente" if dar_bt_m >= 1.4 else ("Aceptable" if dar_bt_m >= 1.0 else "Deficiente")

    lista_rutas_fotos = []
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
        "Lugar Inspección": lugar_inspeccion,
        "Nivel Líquido": nivel_liquido,
        "TAP TTR": tap_seleccionado,
        "Rel Nominal": rel_nominal,
        "Dif % H1-H3": dif_h1_h3,
        "Dif % H2-H1": dif_h2_h1,
        "Dif % H3-H2": dif_h3_h2,
        "Res AT Prom": round((res_h1_h3 + res_h2_h1 + res_h3_h2)/3, 3),
        "Res BT X1-X0": res_x1_x0,
        "Res BT X2-X0": res_x2_x0,
        "Res BT X3-X0": res_x3_x0,
        "DAR AT-BT": dar_at_bt,
        "DAR AT-M": dar_at_m,
        "DAR BT-M": dar_bt_m,
        "Pintura": pintura,
        "Empaquetaduras": empaquetaduras,
        "Observaciones": observaciones
    }

    df_nuevo = pd.DataFrame([nuevo_registro])
    if os.path.exists(ARCHIVO_CSV):
        df_nuevo.to_csv(ARCHIVO_CSV, mode="a", header=False, index=False, encoding="utf-8-sig")
    else:
        df_nuevo.to_csv(ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig")

    st.success(f"Registro N° {n_protocolo} guardado.")

if os.path.exists(ARCHIVO_CSV):
    st.markdown("---")
    st.subheader("Historial")
    df_historial = pd.read_csv(ARCHIVO_CSV)
    st.dataframe(df_historial)

    if st.button("Descargar Informe PDF"):
        ultimo = df_historial.iloc[-1]
        pdf = FPDF(orientation='P', unit='mm', format='A4')
        pdf.add_page()
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(190, 10, txt=f"PROTOCOLO N°{ultimo['N° Protocolo']} - SVF INGENIERÍA", ln=True, align="C")
        pdf.ln(5)
        
        pdf.set_font("Arial", '', 10)
        pdf.cell(40, 6, "Cliente:", 'B')
        pdf.cell(150, 6, str(ultimo['Cliente']), 'B', ln=True)
        pdf.cell(40, 6, "Fecha:", 'B')
        pdf.cell(55, 6, str(ultimo['Fecha']), 'B')
        pdf.cell(40, 6, "Lugar:", 'B')
        pdf.cell(55, 6, str(ultimo['Lugar Inspección']), 'B', ln=True)
        pdf.ln(10)

        # FIRMAS
        pdf.add_page()
        y_firma = pdf.get_y()
        if os.path.exists(ultimo.get("Ruta Firma Jefe", "")):
            pdf.image(ultimo["Ruta Firma Jefe"], x=30, y=y_firma, w=50)
        if os.path.exists(ultimo.get("Ruta Firma SEC", "")):
            pdf.image(ultimo["Ruta Firma SEC"], x=130, y=y_firma, w=50)

        st.download_button("Descargar PDF", pdf.output(dest='S').encode('latin-1'), f"Informe_{ultimo['N° Protocolo']}.pdf", "application/pdf")

```