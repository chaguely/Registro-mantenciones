import math
import os
from datetime import date
from fpdf import FPDF
import pandas as pd
import streamlit as st

# Configuración inicial
st.set_page_config(
    page_title="Protocolo Transformadores - SVF", layout="wide"
)

st.title("Protocolo de Medición - SVF Ingeniería")
st.markdown("---")

ARCHIVO_CSV = "registros_transformadores.csv"
CARPETA_FOTOS = "fotos_equipo"

if not os.path.exists(CARPETA_FOTOS):
    os.makedirs(CARPETA_FOTOS)


def buscar_imagen(base_name):
    """Busca el archivo en el repositorio aceptando doble extensión o extensiones estándar."""
    for ext in [".png.jpeg", ".png", ".jpg", ".jpeg"]:
        ruta = base_name + ext
        if os.path.exists(ruta):
            return ruta
    return None


RUTA_LOGO = buscar_imagen("logo_svf")
RUTA_FIRMA_SEC = buscar_imagen("firma_sec")
RUTA_FIRMA_OBRA = buscar_imagen("firma_obra")

# ==========================================
# 1. IDENTIFICACIÓN Y CONDICIONES DEL EQUIPO
# ==========================================
st.subheader("1. Identificación y Condiciones del Equipo")
col1, col2, col3, col4 = st.columns(4)
with col1:
    n_protocolo = st.text_input("N° Protocolo", placeholder="Ej: 479")
    cliente = st.text_input("Cliente", placeholder="Ej: DP WORLD LIRQUEN S.A.")
with col2:
    id_equipo = st.text_input("ID / Ubicación del Equipo", placeholder="Ej: Transformador N°14")
    n_serie = st.text_input("N° de Serie", placeholder="Ej: 27693")
with col3:
    fecha_inspeccion = st.date_input("Fecha de Inspección", value=date.today())
    temp_ambiente = st.number_input("Temp. Ambiente (°C)", value=20.0, step=0.1, format="%.1f")
with col4:
    humedad = st.number_input("Humedad (%)", value=50.0, step=0.1, format="%.1f")
    temp_liquido = st.number_input("Temp. Líquido (°C)", value=30.0, step=0.1, format="%.1f")

c_lug1, c_lug2 = st.columns(2)
with c_lug1:
    lugar_inspeccion = st.selectbox("Lugar de Inspección", ["Terreno", "Taller", "Almacen", "Contratista"])
with c_lug2:
    nivel_liquido = st.text_input("Nivel de Líquido", placeholder="Ej: Normal")

fotos_equipo = st.file_uploader(
    "Registro Fotográfico del Equipo (Máx. 10 fotos)",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
)

# Aviso si falta subir alguna de las 3 imágenes fijas a GitHub
faltantes = []
if not RUTA_LOGO:
    faltantes.append("logo_svf.png.jpeg")
if not RUTA_FIRMA_SEC:
    faltantes.append("firma_sec.png.jpeg")
if not RUTA_FIRMA_OBRA:
    faltantes.append("firma_obra.png.jpeg")

if faltantes:
    st.warning(f"Falta subir a GitHub: {', '.join(faltantes)}")

st.markdown("---")

# ==========================================
# 2. PRUEBAS ELÉCTRICAS (Cálculo en tiempo real)
# ==========================================
st.subheader("2. Pruebas Eléctricas")

# Razón de Transformación (TTR)
st.markdown("**Razón de Transformación (TTR)**")
ttr_cols = st.columns(3)
v1_input = ttr_cols[0].number_input("Tensión Primaria V1 (V)", value=13200.0, step=10.0, format="%.0f")
v2_input = ttr_cols[1].number_input("Tensión Secundaria V2 (V)", value=400.0, step=1.0, format="%.0f")

rel_nominal = round((v1_input * math.sqrt(3)) / v2_input, 3) if v2_input > 0 else 0.0
ttr_cols[2].metric("Relación Nominal Calculada", f"{rel_nominal:.3f}")

ttr_med_cols = st.columns(3)
h1_h3 = ttr_med_cols[0].number_input("H1-H3 Medido", value=0.000, step=0.001, format="%.3f")
h2_h1 = ttr_med_cols[1].number_input("H2-H1 Medido", value=0.000, step=0.001, format="%.3f")
h3_h2 = ttr_med_cols[2].number_input("H3-H2 Medido", value=0.000, step=0.001, format="%.3f")

if rel_nominal > 0:
    dif_h1_h3 = round(((rel_nominal - h1_h3) / rel_nominal) * 100, 4)
    dif_h2_h1 = round(((rel_nominal - h2_h1) / rel_nominal) * 100, 4)
    dif_h3_h2 = round(((rel_nominal - h3_h2) / rel_nominal) * 100, 4)
else:
    dif_h1_h3, dif_h2_h1, dif_h3_h2 = 0.0, 0.0, 0.0

st.write("**Fórmula de Diferencia %:** ((Rel. Nominal - Medido) / Rel. Nominal) * 100")
st.info(
    f"• H1-H3: (({rel_nominal} - {h1_h3}) / {rel_nominal}) * 100 = **{dif_h1_h3}%**\n"
    f"• H2-H1: (({rel_nominal} - {h2_h1}) / {rel_nominal}) * 100 = **{dif_h2_h1}%**\n"
    f"• H3-H2: (({rel_nominal} - {h3_h2}) / {rel_nominal}) * 100 = **{dif_h3_h2}%**"
)

st.markdown("---")

# Resistencia de los Enrollados
st.markdown("**Resistencia de los Enrollados (Microhmetro)**")
res_at_cols = st.columns(3)
res_h1_h3 = res_at_cols[0].number_input("AT H1-H3 (Ohm)", value=0.000, step=0.001, format="%.3f")
res_h2_h1 = res_at_cols[1].number_input("AT H2-H1 (Ohm)", value=0.000, step=0.001, format="%.3f")
res_h3_h2 = res_at_cols[2].number_input("AT H3-H2 (Ohm)", value=0.000, step=0.001, format="%.3f")

res_bt_cols = st.columns(3)
res_x1_x0 = res_bt_cols[0].number_input("BT X1-X0 (mOhm)", value=0.000, step=0.001, format="%.3f")
res_x2_x0 = res_bt_cols[1].number_input("BT X2-X0 (mOhm)", value=0.000, step=0.001, format="%.3f")
res_x3_x0 = res_bt_cols[2].number_input("BT X3-X0 (mOhm)", value=0.000, step=0.001, format="%.3f")

st.markdown("---")

# Aislación (Megohmetro - Test DAR en tiempo real)
st.markdown("**Aislación (Megohmetro - Test DAR = Lectura 60s / Lectura 30s)**")
ais_cols = st.columns(3)

with ais_cols[0]:
    st.caption("AT - BT (5 kV)")
    dar_at_bt_30 = st.number_input("AT-BT Inicial 30s (GOhm)", value=0.00, step=0.01, format="%.2f")
    dar_at_bt_60 = st.number_input("AT-BT Final 60s (GOhm)", value=0.00, step=0.01, format="%.2f")
    dar_at_bt = round(dar_at_bt_60 / dar_at_bt_30, 2) if dar_at_bt_30 > 0 else 0.0
    cond_dar_at_bt = "Aceptable" if dar_at_bt >= 1.0 else "No Aceptable"
    st.metric("DAR AT-BT", f"{dar_at_bt:.2f}", delta=cond_dar_at_bt, delta_color="normal" if dar_at_bt >= 1.0 else "inverse")

with ais_cols[1]:
    st.caption("AT - M (5 kV)")
    dar_at_m_30 = st.number_input("AT-M Inicial 30s (GOhm)", value=0.00, step=0.01, format="%.2f")
    dar_at_m_60 = st.number_input("AT-M Final 60s (GOhm)", value=0.00, step=0.01, format="%.2f")
    dar_at_m = round(dar_at_m_60 / dar_at_m_30, 2) if dar_at_m_30 > 0 else 0.0
    cond_dar_at_m = "Aceptable" if dar_at_m >= 1.0 else "No Aceptable"
    st.metric("DAR AT-M", f"{dar_at_m:.2f}", delta=cond_dar_at_m, delta_color="normal" if dar_at_m >= 1.0 else "inverse")

with ais_cols[2]:
    st.caption("BT - M (500 V)")
    dar_bt_m_30 = st.number_input("BT-M Inicial 30s (GOhm)", value=0.00, step=0.01, format="%.2f")
    dar_bt_m_60 = st.number_input("BT-M Final 60s (GOhm)", value=0.00, step=0.01, format="%.2f")
    dar_bt_m = round(dar_bt_m_60 / dar_bt_m_30, 2) if dar_bt_m_30 > 0 else 0.0
    cond_dar_bt_m = "Aceptable" if dar_bt_m >= 1.0 else "No Aceptable"
    st.metric("DAR BT-M", f"{dar_bt_m:.2f}", delta=cond_dar_bt_m, delta_color="normal" if dar_bt_m >= 1.0 else "inverse")

st.markdown("---")

# ==========================================
# FORMULARIO PARA INSPECCIÓN Y GUARDADO
# ==========================================
with st.form("form_transformador"):
    # 3. INSPECCIÓN VISUAL
    st.subheader("3. Inspección Visual")
    insp_col1, insp_col2 = st.columns(2)
    with insp_col1:
        pintura = st.radio("Pintura", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        empaquetaduras = st.radio("Empaquetaduras", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        aisladores_at = st.radio("Aisladores AT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        aisladores_bt = st.radio("Aisladores BT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        termometro = st.radio("Termómetro", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        indicador_nivel = st.radio("Indicador de Nivel", ["Buen Estado", "Regular", "Malo"], horizontal=True)

    with insp_col2:
        valvula = st.radio("Válvula de Drenaje", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        prensas_at = st.radio("Prensas AT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        prensas_bt = st.radio("Prensas BT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        copete_at = st.radio("Copete AT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        copete_bt = st.radio("Copete BT", ["Buen Estado", "Regular", "Malo"], horizontal=True)
        flanges = st.radio("Flanges", ["Buen Estado", "Regular", "Malo"], horizontal=True)

    st.markdown("---")

    # 4. CALIFICACIÓN Y DESTINO
    st.subheader("4. Calificación y Destino")
    c_cal1, c_cal2, c_cal3 = st.columns(3)
    with c_cal1:
        st.write("**Condición según Inspección:**")
        cond_reut = st.checkbox("Reutilizable (REUT)")
        cond_mant = st.checkbox("Mantención en Taller (MANT)")
        cond_malo = st.checkbox("Baja (MALO)")

    with c_cal2:
        st.write("**Status de Usuario para Destino:**")
        stat_inst = st.checkbox("Instalable (INST)")
        stat_repa = st.checkbox("Para reparación (REPA)")
        stat_bfal = st.checkbox("Baja por falla (BFAL)")
        stat_bobs = st.checkbox("Baja por obsolecencia (BOBS)")
        stat_brob = st.checkbox("Baja por robo (BROB)")

    with c_cal3:
        st.write("**Tipo de Mantenimiento Requerido:**")
        mcm = st.checkbox("Mant. correctivo mayor (MCM)")
        mpb = st.checkbox("Mant. preventivo básico (MPB)")
        na = st.checkbox("No aplica (NA)")

    st.markdown("---")

    # 5. OBSERVACIONES GENERALES
    st.subheader("5. Observaciones Generales")
    observaciones = st.text_area("Detalle de hallazgos y recomendaciones:", height=150)

    enviado = st.form_submit_button("Guardar Registro")

if enviado:
    # Cálculo resistencia corregida a 75 °C
    prom_res_at = (res_h1_h3 + res_h2_h1 + res_h3_h2) / 3.0
    factor_temp = (235.0 + 75.0) / (235.0 + temp_ambiente)
    res_at_75 = round(prom_res_at * factor_temp, 4)

    lista_rutas_fotos = []
    if fotos_equipo:
        for i, archivo_foto in enumerate(fotos_equipo[:10]):
            ext_f = os.path.splitext(archivo_foto.name)[1] or ".jpg"
            ruta_foto = os.path.join(CARPETA_FOTOS, f"protocolo_{n_protocolo}_foto_{i+1}{ext_f}")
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
        "V1 (V)": v1_input,
        "V2 (V)": v2_input,
        "Rel Nominal": rel_nominal,
        "TTR H1-H3": h1_h3,
        "TTR H2-H1": h2_h1,
        "TTR H3-H2": h3_h2,
        "Dif % H1-H3": dif_h1_h3,
        "Dif % H2-H1": dif_h2_h1,
        "Dif % H3-H2": dif_h3_h2,
        "Res AT H1-H3": res_h1_h3,
        "Res AT H2-H1": res_h2_h1,
        "Res AT H3-H2": res_h3_h2,
        "Res AT 75C": res_at_75,
        "Res BT X1-X0": res_x1_x0,
        "Res BT X2-X0": res_x2_x0,
        "Res BT X3-X0": res_x3_x0,
        "AT-BT 30s": dar_at_bt_30,
        "AT-BT 60s": dar_at_bt_60,
        "DAR AT-BT": dar_at_bt,
        "Estado DAR AT-BT": cond_dar_at_bt,
        "AT-M 30s": dar_at_m_30,
        "AT-M 60s": dar_at_m_60,
        "DAR AT-M": dar_at_m,
        "Estado DAR AT-M": cond_dar_at_m,
        "BT-M 30s": dar_bt_m_30,
        "BT-M 60s": dar_bt_m_60,
        "DAR BT-M": dar_bt_m,
        "Estado DAR BT-M": cond_dar_bt_m,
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
        "REUT": "X" if cond_reut else " ",
        "MANT": "X" if cond_mant else " ",
        "MALO": "X" if cond_malo else " ",
        "INST": "X" if stat_inst else " ",
        "REPA": "X" if stat_repa else " ",
        "BFAL": "X" if stat_bfal else " ",
        "BOBS": "X" if stat_bobs else " ",
        "BROB": "X" if stat_brob else " ",
        "MCM": "X" if mcm else " ",
        "MPB": "X" if mpb else " ",
        "NA": "X" if na else " ",
        "Observaciones": observaciones,
        "Rutas Fotos": "|".join(lista_rutas_fotos),
    }

    df_nuevo = pd.DataFrame([nuevo_registro])
    if os.path.exists(ARCHIVO_CSV):
        df_nuevo.to_csv(ARCHIVO_CSV, mode="a", header=False, index=False, encoding="utf-8-sig")
    else:
        df_nuevo.to_csv(ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig")

    st.success(f"Registro N° {n_protocolo} guardado correctamente.")


def limpiar_texto(texto):
    if pd.isna(texto):
        return ""
    return str(texto).encode("latin-1", "replace").decode("latin-1")


if os.path.exists(ARCHIVO_CSV):
    st.markdown("---")
    st.subheader("Historial y Descarga de Entregables")
    df_historial = pd.read_csv(ARCHIVO_CSV)
    st.dataframe(df_historial, use_container_width=True)

    ultimo = df_historial.iloc[-1]

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=12)

    # ENCABEZADO OFICIAL CON LOGO CIRCULAR DE SVF
    y_header = pdf.get_y()
    if RUTA_LOGO:
        pdf.rect(10, y_header, 24, 16)
        pdf.image(RUTA_LOGO, x=15, y=y_header + 1, w=14, h=14)

        pdf.set_xy(34, y_header)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(
            166,
            9,
            txt=limpiar_texto(
                f"PROTOCOLO DE MEDICION N°{ultimo.get('N° Protocolo', '')} - DIAGNOSTICO DE TRANSFORMADOR"
            ),
            border=1,
            ln=True,
            align="C",
        )
        pdf.set_x(34)
        pdf.set_font("Arial", "", 8)
        pdf.cell(
            166,
            7,
            txt="SVF INGENIERIA ELECTRICA E INDUSTRIAL | RUT: 76.251.578-4",
            border=1,
            ln=True,
            align="C",
        )
    else:
        pdf.set_font("Arial", "B", 12)
        pdf.cell(
            190,
            8,
            txt=limpiar_texto(
                f"PROTOCOLO DE MEDICION N°{ultimo.get('N° Protocolo', '')} - INSPECCION Y DIAGNOSTICO DE TRANSFORMADOR"
            ),
            border=1,
            ln=True,
            align="C",
        )
        pdf.set_font("Arial", "", 8)
        pdf.cell(
            190,
            5,
            txt="SVF INGENIERIA ELECTRICA E INDUSTRIAL | RUT: 76.251.578-4",
            border=1,
            ln=True,
            align="C",
        )

    pdf.ln(3)

    # 1. IDENTIFICACIÓN
    pdf.set_font("Arial", "B", 9)
    pdf.set_fill_color(220, 230, 242)
    pdf.cell(190, 6, txt=" 1. IDENTIFICACION / INFORMACION GENERAL", border=1, ln=True, fill=True)
    pdf.set_font("Arial", "", 8)

    pdf.cell(40, 5, "Nombre de Cliente:", border=1)
    pdf.cell(150, 5, limpiar_texto(ultimo.get("Cliente", "")), border=1, ln=True)

    pdf.cell(40, 5, "ID / Ubicación Equipo:", border=1)
    pdf.cell(75, 5, limpiar_texto(ultimo.get("ID Equipo", "")), border=1)
    pdf.cell(35, 5, "N° de Serie:", border=1)
    pdf.cell(40, 5, limpiar_texto(ultimo.get("N° Serie", "")), border=1, ln=True)

    pdf.cell(40, 5, "Fecha Inspección:", border=1)
    pdf.cell(35, 5, limpiar_texto(ultimo.get("Fecha", "")), border=1)
    pdf.cell(30, 5, "T. Amb. (°C):", border=1)
    pdf.cell(25, 5, f"{ultimo.get('Temp. Amb (°C)', '')} °C", border=1)
    pdf.cell(30, 5, "Humedad (%):", border=1)
    pdf.cell(30, 5, f"{ultimo.get('Humedad (%)', '')} %", border=1, ln=True)

    pdf.cell(40, 5, "Lugar de Inspección:", border=1)
    pdf.cell(35, 5, limpiar_texto(ultimo.get("Lugar Inspección", "")), border=1)
    pdf.cell(30, 5, "T. Líquido (°C):", border=1)
    pdf.cell(25, 5, f"{ultimo.get('Temp. Líquido (°C)', '')} °C", border=1)
    pdf.cell(30, 5, "Nivel Líquido:", border=1)
    pdf.cell(30, 5, limpiar_texto(ultimo.get("Nivel Líquido", "")), border=1, ln=True)
    pdf.ln(3)

    # 2. PRUEBAS ELÉCTRICAS
    pdf.set_font("Arial", "B", 9)
    pdf.cell(190, 6, txt=" 2. PRUEBAS ELECTRICAS", border=1, ln=True, fill=True)

    # TTR
    pdf.set_font("Arial", "B", 8)
    pdf.cell(190, 5, txt=" Razon de Transformacion (TTR)", border=1, ln=True)
    pdf.set_font("Arial", "", 8)
    pdf.cell(32, 5, "Rel. Nominal", border=1, align="C")
    pdf.cell(32, 5, "H1-H3 / X1-X0", border=1, align="C")
    pdf.cell(21, 5, "%Dif H1-H3", border=1, align="C")
    pdf.cell(32, 5, "H2-H1 / X2-X0", border=1, align="C")
    pdf.cell(21, 5, "%Dif H2-H1", border=1, align="C")
    pdf.cell(31, 5, "H3-H2 / X3-X0", border=1, align="C")
    pdf.cell(21, 5, "%Dif H3-H2", border=1, align="C", ln=True)

    pdf.cell(32, 5, str(ultimo.get("Rel Nominal", "")), border=1, align="C")
    pdf.cell(32, 5, str(ultimo.get("TTR H1-H3", "")), border=1, align="C")
    pdf.cell(21, 5, f"{ultimo.get('Dif % H1-H3', '')}%", border=1, align="C")
    pdf.cell(32, 5, str(ultimo.get("TTR H2-H1", "")), border=1, align="C")
    pdf.cell(21, 5, f"{ultimo.get('Dif % H2-H1', '')}%", border=1, align="C")
    pdf.cell(31, 5, str(ultimo.get("TTR H3-H2", "")), border=1, align="C")
    pdf.cell(21, 5, f"{ultimo.get('Dif % H3-H2', '')}%", border=1, align="C", ln=True)
    pdf.ln(2)

    # Resistencias
    pdf.set_font("Arial", "B", 8)
    pdf.cell(190, 5, txt=" Resistencia de los Enrollados (Microhmetro)", border=1, ln=True)
    pdf.set_font("Arial", "", 8)
    pdf.cell(47, 5, f"AT H1-H3: {ultimo.get('Res AT H1-H3', '')} Ohm", border=1)
    pdf.cell(47, 5, f"AT H2-H1: {ultimo.get('Res AT H2-H1', '')} Ohm", border=1)
    pdf.cell(48, 5, f"AT H3-H2: {ultimo.get('Res AT H3-H2', '')} Ohm", border=1)
    pdf.cell(48, 5, f"Rm a 75°C: {ultimo.get('Res AT 75C', '')} Ohm", border=1, ln=True)

    pdf.cell(63, 5, f"BT X1-X0: {ultimo.get('Res BT X1-X0', '')} mOhm", border=1)
    pdf.cell(63, 5, f"BT X2-X0: {ultimo.get('Res BT X2-X0', '')} mOhm", border=1)
    pdf.cell(64, 5, f"BT X3-X0: {ultimo.get('Res BT X3-X0', '')} mOhm", border=1, ln=True)
    pdf.ln(2)

    # Aislación DAR
    pdf.set_font("Arial", "B", 8)
    pdf.cell(190, 5, txt=" Aislacion (Megohmetro - Test DAR >= 1.0 Aceptable)", border=1, ln=True)
    pdf.set_font("Arial", "", 8)
    pdf.cell(45, 5, "Circuito", border=1)
    pdf.cell(35, 5, "Inicial (30 s)", border=1, align="C")
    pdf.cell(35, 5, "Final (60 s)", border=1, align="C")
    pdf.cell(30, 5, "Indice DAR", border=1, align="C")
    pdf.cell(45, 5, "Condicion Aislamiento", border=1, align="C", ln=True)

    for circuito, p30, p60, pdar, pest in [
        ("AT - BT (5 kV)", "AT-BT 30s", "AT-BT 60s", "DAR AT-BT", "Estado DAR AT-BT"),
        ("AT - M (5 kV)", "AT-M 30s", "AT-M 60s", "DAR AT-M", "Estado DAR AT-M"),
        ("BT - M (500 V)", "BT-M 30s", "BT-M 60s", "DAR BT-M", "Estado DAR BT-M"),
    ]:
        pdf.cell(45, 5, circuito, border=1)
        pdf.cell(35, 5, f"{ultimo.get(p30, '')} GOhm", border=1, align="C")
        pdf.cell(35, 5, f"{ultimo.get(p60, '')} GOhm", border=1, align="C")
        pdf.cell(30, 5, str(ultimo.get(pdar, "")), border=1, align="C")
        pdf.cell(45, 5, limpiar_texto(ultimo.get(pest, "")), border=1, align="C", ln=True)
    pdf.ln(3)

    # 3. INSPECCIÓN VISUAL
    pdf.set_font("Arial", "B", 9)
    pdf.cell(190, 6, txt=" 3. INSPECCION VISUAL", border=1, ln=True, fill=True)
    pdf.set_font("Arial", "", 8)

    insp_items = [
        ("Pintura", "Pintura", "Valvula de drenaje", "Válvula Drenaje"),
        ("Empaquetaduras", "Empaquetaduras", "Prensas AT", "Prensas AT"),
        ("Aisladores AT", "Aisladores AT", "Prensas BT", "Prensas BT"),
        ("Aisladores BT", "Aisladores BT", "Copete AT", "Copete AT"),
        ("Termometro", "Termómetro", "Copete BT", "Copete BT"),
        ("Indicador de Nivel", "Indicador Nivel", "Flanges", "Flanges"),
    ]
    for l1, k1, l2, k2 in insp_items:
        pdf.cell(35, 5, l1, border=1)
        pdf.cell(60, 5, limpiar_texto(ultimo.get(k1, "")), border=1)
        pdf.cell(35, 5, l2, border=1)
        pdf.cell(60, 5, limpiar_texto(ultimo.get(k2, "")), border=1, ln=True)
    pdf.ln(3)

    # 4. OBSERVACIONES GENERALES
    pdf.set_font("Arial", "B", 9)
    pdf.cell(190, 6, txt=" 4. OBSERVACIONES GENERALES", border=1, ln=True, fill=True)
    pdf.set_font("Arial", "", 8)
    pdf.multi_cell(190, 5, limpiar_texto(ultimo.get("Observaciones", "")), border=1)
    pdf.ln(3)

    # 5. CALIFICACIÓN Y DESTINO
    pdf.set_font("Arial", "B", 8)
    pdf.cell(63, 5, "Calificacion definitiva:", border=1, fill=True)
    pdf.cell(63, 5, "Status de usuario para destino:", border=1, fill=True)
    pdf.cell(64, 5, "Tipo de Mantenimiento requerido:", border=1, fill=True, ln=True)

    pdf.set_font("Arial", "", 8)
    pdf.cell(63, 5, f"Reutilizable (REUT): [{ultimo.get('REUT', ' ')}]", border=1)
    pdf.cell(63, 5, f"Baja por falla (BFAL): [{ultimo.get('BFAL', ' ')}]", border=1)
    pdf.cell(64, 5, f"Mant. correctivo mayor (MCM): [{ultimo.get('MCM', ' ')}]", border=1, ln=True)

    pdf.cell(63, 5, f"Mantencion Taller (MANT): [{ultimo.get('MANT', ' ')}]", border=1)
    pdf.cell(63, 5, f"Baja obsolescencia (BOBS): [{ultimo.get('BOBS', ' ')}]", border=1)
    pdf.cell(64, 5, f"Mant. preventivo basico (MPB): [{ultimo.get('MPB', ' ')}]", border=1, ln=True)

    pdf.cell(63, 5, f"Baja (MALO): [{ultimo.get('MALO', ' ')}]", border=1)
    pdf.cell(63, 5, f"Baja por robo (BROB): [{ultimo.get('BROB', ' ')}]", border=1)
    pdf.cell(64, 5, f"No aplica (NA): [{ultimo.get('NA', ' ')}]", border=1, ln=True)

    pdf.cell(63, 5, "", border=1)
    pdf.cell(63, 5, f"Para reparacion (REPA): [{ultimo.get('REPA', ' ')}]", border=1)
    pdf.cell(64, 5, f"Instalable (INST): [{ultimo.get('INST', ' ')}]", border=1, ln=True)
    pdf.ln(6)

    # 6. BLOQUE DE FIRMAS FIJAS Y PIE DOCUMENTAL
    if pdf.get_y() > 235:
        pdf.add_page()

    y_firma = pdf.get_y()

    if RUTA_FIRMA_SEC:
        pdf.image(RUTA_FIRMA_SEC, x=35, y=y_firma, w=38, h=20)

    if RUTA_FIRMA_OBRA:
        pdf.image(RUTA_FIRMA_OBRA, x=130, y=y_firma, w=42, h=20)

    pdf.ln(22)
    pdf.set_font("Arial", "B", 8)
    pdf.cell(95, 4, txt="Ingeniero Electrico Aut. SEC, clase A", align="C")
    pdf.cell(95, 4, txt="Ingeniero a Cargo de la Obra - SVF", align="C", ln=True)
    pdf.set_font("Arial", "", 8)
    pdf.cell(95, 4, txt="RUT: 10.865.479-1", align="C")
    pdf.cell(95, 4, txt="SVF INGENIERIA ELECT. E INDUST.", align="C", ln=True)
    pdf.ln(4)

    pdf.set_font("Arial", "", 7)
    pdf.cell(95, 4, "ELABORADO POR: Sr. Santiago Vasquez Fuentealba", border=1)
    pdf.cell(30, 4, "DPTO.: ELECT/PREV.", border=1)
    pdf.cell(65, 4, f"APLICABLE A: {limpiar_texto(ultimo.get('Cliente', ''))[:28]}", border=1, ln=True)
    pdf.cell(95, 4, "REVISADO / APROBADO: SVF INGENIERIA ELECTRICA", border=1)
    pdf.cell(30, 4, "REV.: 4", border=1)
    pdf.cell(65, 4, f"FECHA: {limpiar_texto(ultimo.get('Fecha', ''))}", border=1, ln=True)

    # ANEXO FOTOGRÁFICO (si se subieron fotos del equipo)
    rutas_fotos_str = str(ultimo.get("Rutas Fotos", ""))
    if rutas_fotos_str and rutas_fotos_str != "nan":
        fotos_validas = [r for r in rutas_fotos_str.split("|") if r and os.path.exists(r)]
        if fotos_validas:
            pdf.add_page()
            pdf.set_font("Arial", "B", 10)
            pdf.cell(190, 7, txt=f"ANEXO FOTOGRAFICO - PROTOCOLO N°{ultimo.get('N° Protocolo', '')}", border=1, ln=True, align="C", fill=True)
            pdf.ln(4)
            x_positions = [15, 110]
            for idx, ruta_f in enumerate(fotos_validas):
                col_idx = idx % 2
                if col_idx == 0 and idx > 0:
                    pdf.ln(68)
                if pdf.get_y() > 215:
                    pdf.add_page()
                pdf.image(ruta_f, x=x_positions[col_idx], y=pdf.get_y(), w=85, h=62)

    pdf_bytes = bytes(pdf.output())

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        st.download_button(
            label="Descargar PDF",
            data=pdf_bytes,
            file_name=f"Protocolo_{ultimo.get('N° Protocolo', 'SVF')}.pdf",
            mime="application/pdf",
        )
    with col_btn2:
        st.download_button(
            label="Descargar Historial en Excel (.csv)",
            data=df_historial.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
            file_name="registros_svf.csv",
            mime="text/csv",
        )