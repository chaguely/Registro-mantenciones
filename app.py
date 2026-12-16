import streamlit as st
import pandas as pd
import os
from datetime import date
from fpdf import FPDF
import io
import math

# Configuración inicial
st.set_page_config(page_title="Protocolo Transformadores - SVF", layout="wide")

st.title("Protocolo de Medición - SVF Ingeniería (Formato Oficial)")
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
        n_protocolo = st.text_input("N° Protocolo", value="480")
        cliente = st.text_input("Cliente", value="DP WORLD LIRQUEN S.A. - Transformador N°14 (DEPOSITOS, Cerro Verde)")
    with col2:
        id_equipo = st.text_input("ID del Equipo", value="Transformador N°14")
        n_serie = st.text_input("N° de Serie", value="27693")
    with col3:
        fecha_inspeccion = st.date_input("Fecha de Inspección", value=date.today())
        temp_ambiente = st.number_input("Temp. Ambiente (°C)", value=25.8, step=0.1)
    with col4:
        humedad = st.number_input("Humedad (%)", value=52.8, step=0.1)
        temp_liquido = st.number_input("Temp. Líquido (°C)", value=33.0, step=0.1)

    lugar_inspeccion = st.pills("Lugar de Inspección", ["Taller", "Almacen", "Terreno", "Contratista"], default="Terreno")
    nivel_liquido = st.selectbox("Nivel de Líquido", ["Normal", "Bajo", "Alto", "No Aplica"], index=0)
    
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

    # Razón de Transformación (TTR)
    st.markdown("**Razón de Transformación (TTR - AEMC 172153PDDV)**")
    st.markdown("_Nota: El sistema calculará automáticamente la relación nominal y % diferencial._")
    
    ttr_data = []
    ttr_cols = st.columns(5)
    taps = [1, 2, 3, 4, 5]
    v1_vals = [15180, 14520, 13860, 13530, 13200]
    
    with st.container():
        c_head1, c_head2, c_head3, c_head4 = st.beta_columns(4) if hasattr(st, 'beta_columns') else st.columns(4)
        c_head1.write("TAP")
        c_head2.write("H1-H3 / X1-X0")
        c_head3.write("H2-H1 / X2-X0")
        c_head4.write("H3-H2 / X3-X0")
        
        filas_ttr = {}
        for tap, v1 in zip(taps, v1_vals):
            r_c1, r_c2, r_c3, r_c4 = st.columns(4)
            r_c1.write(f"TAP {tap} ({v1}V)")
            h1 = r_c2.number_input(f"H1-H3 TAP {tap}", value=65.729 if tap==1 else 0.0, step=0.001, key=f"ttr1_{tap}")
            h2 = r_c3.number_input(f"H2-H1 TAP {tap}", value=65.728 if tap==1 else 0.0, step=0.001, key=f"ttr2_{tap}")
            h3 = r_c4.number_input(f"H3-H2 TAP {tap}", value=65.781 if tap==1 else 0.0, step=0.001, key=f"ttr3_{tap}")
            filas_ttr[tap] = (v1, h1, h2, h3)

    st.markdown("---")
    # Resistencia de los Enrollados
    st.markdown("**Resistencia de los Enrollados (Microhmetro AEMC 174055PEDV)**")
    st.markdown("_Las lecturas AT se corregirán automáticamente a 75°C._")
    
    res_at_cols = st.columns(4)
    tap_res_at = res_at_cols[0].selectbox("TAP Medición AT", [1, 2, 3, 4, 5], index=0)
    res_h1_h3 = res_at_cols[1].number_input("AT H1-H3 (Ω)", value=4.490, step=0.001)
    res_h2_h1 = res_at_cols[2].number_input("AT H2-H1 (Ω)", value=4.815, step=0.001)
    res_h3_h2 = res_at_cols[3].number_input("AT H3-H2 (Ω)", value=4.724, step=0.001)

    res_bt_cols = st.columns(3)
    res_x1_x0 = res_bt_cols[0].number_input("BT X1-X0 (mΩ)", value=1.416, step=0.001)
    res_x2_x0 = res_bt_cols[1].number_input("BT X2-X0 (mΩ)", value=1.415, step=0.001)
    res_x3_x0 = res_bt_cols[2].number_input("BT X3-X0 (mΩ)", value=1.410, step=0.001)

    st.markdown("---")
    # Aislación (Megohmetro Megger)
    st.markdown("**Aislación (Megohmetro Megger - Test DAR en GΩ)**")
    ais_cols = st.columns(3)
    
    with ais_cols[0]:
        st.write("AT - BT (5 kV)")
        dar_at_bt_50 = st.number_input("Inicial 30s AT-BT", value=83.08, step=0.01)
        dar_at_bt_60 = st.number_input("Final 60s AT-BT", value=99.70, step=0.01)
        
    with ais_cols[1]:
        st.write("AT - M (5 kV)")
        dar_at_m_30 = st.number_input("Inicial 30s AT-M", value=37.74, step=0.01)
        dar_at_m_60 = st.number_input("Final 60s AT-M", value=58.50, step=0.01)
        
    with ais_cols[2]:
        st.write("BT - M (500 V)")
        dar_bt_m_30 = st.number_input("Inicial 30s BT-M", value=7.40, step=0.01)
        dar_bt_m_60 = st.number_input("Final 60s BT-M", value=9.03, step=0.01)

    st.markdown("---")
    # 3. INSPECCIÓN VISUAL
    st.subheader("3. Inspección Visual")
    insp_col1, insp_col2 = st.columns(2)
    
    with insp_col1:
        pintura = st.radio("Pintura", ["Buen estado", "Regular estado", "Mal estado"], index=1, horizontal=True)
        empaquetaduras = st.radio("Empaquetaduras", ["Buen estado", "Regular estado", "Mal estado - gorros BT"], index=2, horizontal=True)
        aisladores_at = st.text_input("Aisladores AT", value="Buen estado - (1096X)")
        aisladores_bt = st.text_input("Aisladores BT", value="Buen estado - (1326)")
        termometro = st.radio("Termómetro", ["Buen estado", "Regular", "Malo"], index=0, horizontal=True)
        indicador_nivel = st.radio("Indicador de Nivel", ["Buen estado (cant. Normal)", "Regular", "Malo"], index=0, horizontal=True)

    with insp_col2:
        valvula = st.text_input("Válvula de drenaje", value="Buen estado - de 1\"")
        prensas_at = st.text_input("Prensas AT", value="Buen estado (gorros)")
        prensas_bt = st.text_input("Prensas BT", value="Buen estado (gorros)")
        copete_at = st.text_input("Copete AT", value="Buen estado")
        copete_bt = st.text_input("Copete BT", value="Buen estado")
        flanges = st.text_input("Flanges", value="Regular estado - óxido")

    st.markdown("---")
    # Clasificación y Destino (Casillas X)
    st.subheader("4. Calificación y Destino")
    c_cal1, c_cal2, c_cal3 = st.columns(3)
    
    with c_cal1:
        st.write("Condición según Inspección:")
        cond_reut = st.checkbox("Reutilizable (REUT)", value=True)
        cond_mant = st.checkbox("Mantención en Taller (MANT)", value=False)
        cond_malo = st.checkbox("Baja (MALO)", value=False)
        
    with c_cal2:
        st.write("Status de Usuario para Destino:")
        stat_inst = st.checkbox("Instalable (INST)", value=True)
        stat_repa = st.checkbox("Para reparación (REPA)", value=False)
        stat_bajas = st.multiselect("Bajas", ["Baja por falla (BFAL)", "Baja por obsolecencia (BOBS)", "Baja por robo (BROB)"])

    with c_cal3:
        st.write("Tipo de Mantenimiento Requerido:")
        mcm = st.checkbox("Mant. correctivo mayor (MCM)", value=False)
        mpb = st.checkbox("Mant. preventivo básico (MPB)", value=True)
        na = st.checkbox("No aplica (NA)", value=False)

    st.markdown("---")
    # 5. OBSERVACIONES GENERALES
    st.subheader("5. Observaciones Generales")
    observaciones = st.text_area("Detalle de hallazgos y recomendaciones:", value=(
        "- Se desgasifica el Equipo.\n"
        "- Se toman muestras de aceite para análisis de Laboratorio, FQ y CR.\n"
        "- Se realiza limpieza gral. de equipo, y de bushing MT y BT.\n"
        "- La condición del Aislamiento del Equipo (Test DAR ≥ 1) es 'Excelente' y 'Aceptable'.\n"
        "- Transformador en buen estado, puede seguir en funcionamiento.\n"
        "- Se observan pigmentos de óxido en la base del equipo.\n"
        "- Se deben reemp. empaquetaduras de gorros BT en mal estado."
    ), height=150)

    enviado = st.form_submit_button("Guardar Registro")

if enviado:
    # Lógica de guardado de firmas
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

    # Cálculos Automáticos para TTR y Resistencia
    rel_nominal_t1 = round((v1_vals[0] * math.sqrt(3)) / 400.0, 3)
    dif_h1_h3_t1 = round(((rel_nominal_t1 - filas_ttr[1][1]) / rel_nominal_t1) * 100, 4)
    dif_h2_h1_t1 = round(((rel_nominal_t1 - filas_ttr[1][2]) / rel_nominal_t1) * 100, 4)
    dif_h3_h2_t1 = round(((rel_nominal_t1 - filas_ttr[1][3]) / rel_nominal_t1) * 100, 4)

    # Cálculo de resistencia corregida a 75°C (Fórmula IEEE / Estándar SVF)
    prom_res_at = (res_h1_h3 + res_h2_h1 + res_h3_h2) / 3.0
    factor_temp = (235.0 + 75.0) / (235.0 + temp_ambiente)
    res_at_75 = round(prom_res_at * factor_temp, 4)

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
        "T°. máx. Liq. °C": 42.0,
        "Nivel Líquido": nivel_liquido,
        "Fotos Guardadas": ", ".join(lista_rutas_fotos),
        "TAP TTR 1 (H1-H3)": filas_ttr[1][1],
        "TAP TTR 1 (H2-H1)": filas_ttr[1][2],
        "TAP TTR 1 (H3-H2)": filas_ttr[1][3],
        "Dif % H1-H3": dif_h1_h3_t1,
        "Dif % H2-H1": dif_h2_h1_t1,
        "Dif % H3-H2": dif_h3_h2_t1,
        "Res AT H1-H3 (Ω)": res_h1_h3,
        "Res AT H2-H1 (Ω)": res_h2_h1,
        "Res AT H3-H2 (Ω)": res_h3_h2,
        "Res AT Prom 75°C": res_at_75,
        "Res BT X1-X0 (mΩ)": res_x1_x0,
        "Res BT X2-X0 (mΩ)": res_x2_x0,
        "Res BT X3-X0 (mΩ)": res_x3_x0,
        "Aisl. AT-BT 30s (GΩ)": dar_at_bt_30,
        "Aisl. AT-BT 60s (GΩ)": dar_at_bt_60,
        "DAR AT-BT": dar_at_bt,
        "Diagnóstico DAR AT-BT": cond_dar_at_bt,
        "Aisl. AT-M 30s (GΩ)": dar_at_m_30,
        "Aisl. AT-M 60s (GΩ)": dar_at_m_60,
        "DAR AT-M": dar_at_m,
        "Diagnóstico DAR AT-M": cond_dar_at_m,
        "Aisl. BT-M 30s (GΩ)": dar_bt_m_30,
        "Aisl. BT-M 60s (GΩ)": dar_bt_m_60,
        "DAR BT-M": dar_bt_m,
        "Diagnóstico DAR BT-M": cond_dar_bt_m,
        "Pintura": pintura,
        "Empaquetaduras": empaquetaduras,
        "Aisladores AT": aisladores_at,
        "Aisladores BT": aisladores_bt,
        "Termómetro": termometro,
        "Indicador Nivel": indicador_nivel,
        "Válvula Drenaje": valvula,
        "Prensas AT": prensas_at,
        "Prensas BT": prensas_bt,
        "Copete AT": copete_at,
        "Copete BT": copete_bt,
        "Flanges": flanges,
        "REUT": "X" if cond_reut else "",
        "MANT": "X" if cond_mant else "",
        "MALO": "X" if cond_malo else "",
        "INST": "X" if stat_inst else "",
        "REPA": "X" if stat_repa else "",
        "Bajas": ", ".join(stat_bajas),
        "MCM": "X" if mcm else "",
        "MPB": "X" if mpb else "",
        "NA": "X" if na else "",
        "Observaciones": observaciones,
        "Ruta Firma Jefe": ruta_firma_jefe,
        "Ruta Firma SEC": ruta_firma_sec
    }

    df_nuevo = pd.DataFrame([nuevo_registro])

    if os.path.exists(ARCHIVO_CSV):
        df_nuevo.to_csv(ARCHIVO_CSV, mode="a", header=False, index=False, encoding="utf-8-sig")
    else:
        df_nuevo.to_csv(ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig")

    st.success(f"Registro N° {n_protocolo} guardado exitosamente.")

# VISTA Y EXPORTACIÓN
if os.path.exists(ARCHIVO_CSV):
    st.markdown("---")
    st.subheader("Historial de Registros")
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
        ultimo_registro = df_historial.iloc[-1]
        
        pdf = FPDF(orientation='P', unit='mm', format='A4')
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # --- ENCABEZADO ---
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(190, 8, txt=f"PROTOCOLO DE MEDICIÓN N°{ultimo_registro['N° Protocolo']} - INSPECCIÓN Y DIAGNÓSTICO", ln=True, align="C")
        pdf.set_font("Arial", '', 9)
        pdf.cell(190, 5, txt="SVF INGENIERÍA ELÉCTRICA E INDUSTRIAL | RUT: 76.251.578-4", ln=True, align="C")
        pdf.line(10, 28, 200, 28)
        pdf.ln(5)

        # --- 1. IDENTIFICACIÓN ---
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(220, 230, 242)
        pdf.cell(190, 7, txt=" 1. IDENTIFICACIÓN / INFORMACIÓN GENERAL", ln=True, fill=True)
        pdf.set_font("Arial", '', 9)
        pdf.ln(2)
        
        pdf.cell(45, 6, "Nombre de Cliente:", 'B')
        pdf.cell(145, 6, str(ultimo_registro['Cliente']), 'B', ln=True)
        pdf.cell(45, 6, "Fecha:", 'B')
        pdf.cell(50, 6, str(ultimo_registro['Fecha']), 'B')
        pdf.cell(45, 6, "T. Amb. (°C):", 'B')
        pdf.cell(50, 6, str(ultimo_registro['Temp. Amb (°C)']) + " °C", 'B', ln=True)
        pdf.cell(45, 6, "Humedad (%):", 'B')
        pdf.cell(50, 6, str(ultimo_registro['Humedad (%)']) + " %", 'B')
        pdf.cell(45, 6, "T. Líquido (°C):", 'B')
        pdf.cell(50, 6, str(ultimo_registro['Temp. Líquido (°C)']) + " °C", 'B', ln=True)
        pdf.cell(45, 6, "Lugar de Inspección:", 'B')
        pdf.cell(50, 6, "Terreno", 'B') # Marcado automático según lógica operativa
        pdf.cell(45, 6, "Nivel Líquido:", 'B')
        pdf.cell(50, 6, str(ultimo_registro['Nivel Líquido']), 'B', ln=True)
        pdf.ln(5)

        # --- INFORMACIÓN DEL EQUIPO ---
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(220, 230, 242)
        pdf.cell(190, 7, txt=" INFORMACIÓN TÉCNICA DEL EQUIPO", ln=True, fill=True)
        pdf.set_font("Arial", '', 9)
        pdf.ln(2)
        
        pdf.cell(30, 6, "Marca:", 'B')
        pdf.cell(35, 6, "RHONA", 'B')
        pdf.cell(30, 6, "Serie:", 'B')
        pdf.cell(35, 6, str(ultimo_registro['N° Serie']), 'B')
        pdf.cell(30, 6, "Potencia:", 'B')
        pdf.cell(30, 6, "500 kVA", 'B', ln=True)
        
        pdf.cell(30, 6, "V. Primario:", 'B')
        pdf.cell(35, 6, "13200 V", 'B')
        pdf.cell(30, 6, "V. Secundario:", 'B')
        pdf.cell(35, 6, "400-231 V", 'B')
        pdf.cell(30, 6, "Conexión:", 'B')
        pdf.cell(30, 6, "Dyn1", 'B', ln=True)
        pdf.ln(5)

        # --- PRUEBAS ELÉCTRICAS ---
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(220, 230, 242)
        pdf.cell(190, 7, txt=" 2. PRUEBAS ELÉCTRICAS", ln=True, fill=True)
        pdf.set_font("Arial", '', 8.5)
        pdf.ln(2)

        # TTR
        pdf.set_font("Arial", 'B', 9)
        pdf.cell(190, 6, txt="Razón de Transformación (TTR) - TAP 1", ln=True)
        pdf.set_font("Arial", '', 9)
        pdf.cell(47, 6, "Fase H1-H3/X1-X0", 'B')
        pdf.cell(47, 6, "Fase H2-H1/X2-X0", 'B')
        pdf.cell(47, 6, "Fase H3-H2/X3-X0", 'B')
        pdf.cell(49, 6, "Dif % Máx (≤ 0.5%)", 'B', ln=True)
        
        pdf.cell(47, 6, str(ultimo_registro['TAP TTR 1 (H1-H3)']), 'B')
        pdf.cell(47, 6, str(ultimo_registro['TAP TTR 1 (H2-H1)']), 'B')
        pdf.cell(47, 6, str(ultimo_registro['TAP TTR 1 (H3-H2)']), 'B')
        pdf.cell(49, 6, max(abs(ultimo_registro['Dif % H1-H3']), abs(ultimo_registro['Dif % H2-H1']), abs(ultimo_registro['Dif % H3-H2'])), 'B', ln=True)
        pdf.ln(4)

        # Resistencias
        pdf.set_font("Arial", 'B', 9)
        pdf.cell(190, 6, txt="Resistencia de Enrollados (Microhmetro)", ln=True)
        pdf.set_font("Arial", '', 9)
        pdf.cell(63, 6, f"Prom. AT (Corregido a 75°C): {ultimo_registro['Res AT Prom 75°C']} Ω", ln=True)
        pdf.cell(63, 6, f"BT X1-X0: {ultimo_registro['Res BT X1-X0 (mΩ)']} mΩ", 'B')
        pdf.cell(63, 6, f"BT X2-X0: {ultimo_registro['Res BT X2-X0 (mΩ)']} mΩ", 'B')
        pdf.cell(64, 6, f"BT X3-X0: {ultimo_registro['Res BT X3-X0 (mΩ)']} mΩ", 'B', ln=True)
        pdf.ln(4)

        # Aislación DAR
        pdf.set_font("Arial", 'B', 9)
        pdf.cell(190, 6, txt="Aislación (Megohmetro - Índice DAR ≥ 1)", ln=True)
        pdf.set_font("Arial", '', 9)
        pdf.cell(45, 6, "Prueba", 'B')
        pdf.cell(45, 6, "Inicial (30s)", 'B')
        pdf.cell(45, 6, "Final (60s)", 'B')
        pdf.cell(30, 6, "DAR", 'B')
        pdf.cell(25, 6, "Diagnóstico", 'B', ln=True)

        pdf.cell(45, 6, "AT - BT (5 kV)", 'B')
        pdf.cell(45, 6, str(ultimo_registro['Aisl. AT-BT 30s (GΩ)']) + " GΩ", 'B')
        pdf.cell(45, 6, str(ultimo_registro['Aisl. AT-BT 60s (GΩ)']) + " GΩ", 'B')
        pdf.cell(30, 6, str(ultimo_registro['DAR AT-BT']), 'B')
        pdf.cell(25, 6, str(ultimo_registro['Diagnóstico DAR AT-BT']), 'B', ln=True)

        pdf.cell(45, 6, "AT - M (5 kV)", 'B')
        pdf.cell(45, 6, str(ultimo_registro['Aisl. AT-M 30s (GΩ)']) + " GΩ", 'B')
        pdf.cell(45, 6, str(ultimo_registro['Aisl. AT-M 60s (GΩ)']) + " GΩ", 'B')
        pdf.cell(30, 6, str(ultimo_registro['DAR AT-M']), 'B')
        pdf.cell(25, 6, str(ultimo_registro['Diagnóstico DAR AT-M']), 'B', ln=True)

        pdf.cell(45, 6, "BT - M (500 V)", 'B')
        pdf.cell(45, 6, str(ultimo_registro['Aisl. BT-M 30s (GΩ)']) + " GΩ", 'B')
        pdf.cell(45, 6, str(ultimo_registro['Aisl. BT-M 60s (GΩ)']) + " GΩ", 'B')
        pdf.cell(30, 6, str(ultimo_registro['DAR BT-M']), 'B')
        pdf.cell(25, 6, str(ultimo_registro['Diagnóstico DAR BT-M']), 'B', ln=True)
        pdf.ln(5)

        # --- INSPECCIÓN VISUAL ---
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(220, 230, 242)
        pdf.cell(190, 7, txt=" 3. INSPECCIÓN VISUAL", ln=True, fill=True)
        pdf.set_font("Arial", '', 9)
        pdf.ln(2)

        insp_items = [
            ("Pintura:", ultimo_registro['Pintura'], "Válvula Drenaje:", ultimo_registro['Válvula Drenaje']),
            ("Empaquetaduras:", ultimo_registro['Empaquetaduras'], "Prensas AT:", ultimo_registro['Prensas AT']),
            ("Aisladores AT:", ultimo_registro['Aisladores AT'], "Prensas BT:", ultimo_registro['Prensas BT']),
            ("Aisladores BT:", ultimo_registro['Aisladores BT'], "Copete AT:", ultimo_registro['Copete AT']),
            ("Termómetro:", ultimo_registro['Termómetro'], "Copete BT:", ultimo_registro['Copete BT']),
            ("Indicador Nivel:", ultimo_registro['Indicador Nivel'], "Flanges:", ultimo_registro['Flanges'])
        ]

        for lbl1, val1, lbl2, val2 in insp_items:
            pdf.cell(35, 5, lbl1, 'B')
            pdf.cell(60, 5, str(val1), 'B')
            pdf.cell(35, 5, lbl2, 'B')
            pdf.cell(60, 5, str(val2), 'B', ln=True)
        pdf.ln(5)

        # --- CALIFICACIÓN Y DESTINO ---
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(220, 230, 242)
        pdf.cell(190, 7, txt=" 4. CALIFICACIÓN Y DESTINO OPERATIVO (Marcar con X)", ln=True, fill=True)
        pdf.set_font("Arial", '', 9)
        pdf.ln(2)

        pdf.cell(63, 6, f"Reutilizable: [{ultimo_registro['REUT']}]", 'B')
        pdf.cell(63, 6, f"Instalable: [{ultimo_registro['INST']}]", 'B')
        pdf.cell(64, 6, f"Mant. Preventivo: [{ultimo_registro['MPB']}]", 'B', ln=True)
        
        pdf.cell(63, 6, f"Mant. Taller: [{ultimo_registro['MANT']}]", 'B')
        pdf.cell(63, 6, f"Para Reparación: [{ultimo_registro['REPA']}]", 'B')
        pdf.cell(64, 6, f"Mant. Correctivo Mayor: [{ultimo_registro['MCM']}]", 'B', ln=True)

        pdf.cell(63, 6, f"Baja: [{ultimo_registro['MALO']}]", 'B')
        pdf.cell(63, 6, f"Bajas: {ultimo_registro['Bajas']}", 'B')
        pdf.cell(64, 6, f"No Aplica: [{ultimo_registro['NA']}]", 'B', ln=True)
        pdf.ln(5)

        # --- OBSERVACIONES ---
        pdf.set_font("Arial", 'B', 10)
        pdf.set_fill_color(220, 230, 242)
        pdf.cell(190, 7, txt=" 5. OBSERVACIONES GENERALES", ln=True, fill=True)
        pdf.set_font("Arial", '', 9)
        pdf.ln(2)
        pdf.multi_cell(190, 5, str(ultimo_registro['Observaciones']))
        pdf.ln(10)

        # --- FIRMAS Y CONTROL ---
        pdf.add_page() # Aseguramos espacio para las firmas limpias
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 6, txt="CONTROL DOCUMENTAL Y FIRMAS AUTORIZADAS", ln=True, align="L")
        pdf.ln(15)

        y_firma = pdf.get_y() # Guardamos altura actual
        
        if os.path.exists(ultimo_registro["Ruta Firma Jefe"]):
            pdf.image(ultimo_registro["Ruta Firma Jefe"], x=20, y=y_firma, w=60)
            
        if os.path.exists(ultimo_registro["Ruta Firma SEC"]):
            pdf.image(ultimo_registro["Ruta Firma SEC"], x=120, y=y_firma, w=60)

        pdf.ln(35) # Espacio para la imagen
        pdf.set_font("Arial", 'B', 9)
        pdf.cell(95, 5, txt="Sr. Santiago Vásquez F.", align="C")
        pdf.cell(95, 5, txt="Ingeniero Eléctrico Aut. SEC clase A", align="C", ln=True)
        pdf.cell(95, 5, txt="ELABORADO / APROBADO", align="C")
        pdf.cell(95, 5, txt="RUT: 10.865.479-1", align="C", ln=True)

        pdf_bytes = pdf.output(dest='S')
        
        st.download_button(
            label="Descargar Informe Oficial en PDF",
            data=pdf_bytes,
            file_name=f"Informe_Protocolo_{ultimo_registro['N° Protocolo']}.pdf",
            mime="application/pdf"
        )
