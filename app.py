import io
import math
import os
from datetime import date
from PIL import Image
from fpdf import FPDF
import pandas as pd
import streamlit as st

# Configuración de la aplicación
st.set_page_config(page_title="Protocolo Transformadores - SVF", layout="wide")

st.title("Protocolo de Medición y Diagnóstico - SVF Ingeniería")
st.markdown("---")

ARCHIVO_CSV = "registros_transformadores.csv"
CARPETA_FOTOS = "fotos_equipo"

if not os.path.exists(CARPETA_FOTOS):
    os.makedirs(CARPETA_FOTOS)


# Inicialización segura del estado
if "lista_obs_generales" not in st.session_state:
    st.session_state.lista_obs_generales = []

UNIDADES_OHM = [
    "µΩ",
    "mΩ",
    "Ω",
    "kΩ",
    "MΩ",
    "GΩ",
    "TΩ",
]


def buscar_imagen(base_name):
    """Busca imágenes corporativas."""
    for ext in [".png.jpeg", ".png", ".jpg", ".jpeg"]:
        ruta = base_name + ext
        if os.path.exists(ruta):
            return ruta
    return None


def procesar_firma(ruta_img):
    """Elimina fondo claro de la firma en memoria."""
    if not ruta_img or not os.path.exists(ruta_img):
        return None
    try:
        img = Image.open(ruta_img).convert("RGBA")
        datas = img.getdata()
        new_data = []
        for r, g, b, a in datas:
            if r > 200 and g > 200 and b > 200:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append((r, g, b, a))
        img.putdata(new_data)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
    except Exception:
        return ruta_img


def configurar_fuente_unicode(pdf_obj):
    pares_buscados = [
        ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVu"),
        ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "Liberation"),
        ("FreeSans.ttf", "FreeSansBold.ttf", "FreeSans"),
        ("arial.ttf", "arialbd.ttf", "ArialUni"),
    ]
    directorios = ["/usr/share/fonts", "C:/Windows/Fonts", "."]
    encontrados = {}

    for base_dir in directorios:
        if not os.path.exists(base_dir):
            continue
        for root, _, files in os.walk(base_dir):
            for f in files:
                f_low = f.lower()
                for reg, bold, _ in pares_buscados:
                    if f_low == reg.lower():
                        encontrados[reg] = os.path.join(root, f)
                    elif f_low == bold.lower():
                        encontrados[bold] = os.path.join(root, f)

    for reg, bold, nombre in pares_buscados:
        if reg in encontrados and bold in encontrados:
            try:
                pdf_obj.add_font(nombre, "", encontrados[reg])
                pdf_obj.add_font(nombre, "B", encontrados[bold])
                return nombre, True
            except Exception:
                continue
    return "Arial", False


def limpiar_texto(texto, soporta_unicode=True):
    if pd.isna(texto):
        return ""
    s = str(texto)
    if soporta_unicode:
        return s
    s = s.replace("Ω", "Ohm").replace("µ", "u").replace("≤", "<=")
    return s.encode("latin-1", "replace").decode("latin-1")


RUTA_LOGO = buscar_imagen("logo_svf")
RUTA_FIRMA_SEC = buscar_imagen("firma_sec")
RUTA_FIRMA_OBRA = buscar_imagen("firma_obra")

# ==========================================
# 1. IDENTIFICACIÓN Y CONDICIONES DEL EQUIPO
# ==========================================
st.subheader("1. Identificación y Condiciones del Equipo")

col1, col2, col3, col4 = st.columns(4)
with col1:
    n_protocolo = st.text_input(
        "N° Protocolo", placeholder="Ej: 479", key="in_protocolo"
    )
    cliente = st.text_input(
        "Cliente", placeholder="Ej: DP WORLD LIRQUEN S.A.", key="in_cliente"
    )
with col2:
    id_equipo = st.text_input(
        "ID / Ubicación del Equipo",
        placeholder="Ej: Transformador N°14",
        key="in_id",
    )
    n_serie = st.text_input(
        "N° de Serie", placeholder="Ej: 27693", key="in_serie"
    )
with col3:
    fecha_inspeccion = st.date_input(
        "Fecha de Inspección", value=date.today(), key="in_fecha"
    )
    temp_ambiente = st.number_input(
        "Temp. Ambiente (°C)",
        value=20.0,
        step=0.1,
        format="%.1f",
        key="in_temp_amb",
    )
with col4:
    humedad = st.number_input(
        "Humedad (%)", value=50.0, step=0.1, format="%.1f", key="in_humedad"
    )
    potencia_trafo = st.text_input(
        "Potencia (kVA)", placeholder="Ej: 500", key="in_potencia"
    )

# Lógica del refrigerante solicitada
refrigeracion = st.radio(
    "Tipo de Enfriamiento / Aislamiento",
    ["Seco / Encapsulado", "Sumergido en Líquido"],
    key="in_refrigeracion",
    horizontal=True,
)

if refrigeracion == "Sumergido en Líquido":
    temp_liquido = st.number_input(
        "Temp. Líquido (°C)",
        value=30.0,
        step=0.1,
        format="%.1f",
        key="in_temp_liq",
    )
    nivel_liquido = st.text_input(
        "Nivel de Líquido", placeholder="Ej: Normal", key="in_nivel_liq"
    )
else:
    temp_liquido = "N/A"
    nivel_liquido = "N/A"

c_lug1, c_lug2 = st.columns(2)
with c_lug1:
    lugar_inspeccion = st.selectbox(
        "Lugar de Inspección",
        ["Terreno", "Taller", "Almacen", "Contratista"],
        key="in_lugar",
    )
    tipo_instalacion = st.selectbox(
        "Tipo de Instalación",
        ["Aérea", "Subterránea", "Bajo Techo"],
        key="in_instalacion",
    )
with c_lug2:
    marca_equipo = st.text_input(
        "Marca del Equipo", placeholder="Ej: Schaffner, Rona", key="in_marca"
    )
    # Grupos de conexión explícitos
    grupo_conexion = st.selectbox(
        "Grupo de Conexión",
        ["Dyn1 (H-X)", "Dyn11 (UV)"],
        key="in_grupo_conexion",
    )

st.markdown("---")

# ==========================================
# REGISTRO FOTOGRÁFICO MASIVO (MÁX 15)
# ==========================================
st.subheader("Registro Fotográfico del Equipo (Máx. 15 fotos)")
fotos_equipo = st.file_uploader(
    "Seleccione hasta 15 fotografías del equipo:",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
    key="in_fotos",
)

comentarios_fotos = []
if fotos_equipo:
    st.markdown("**Comentarios por fotografía adjunta:**")
    for idx_f, foto_up in enumerate(fotos_equipo[:15]):  # Límite estricto 15
        c_img, c_com = st.columns([1, 3])
        with c_img:
            st.image(foto_up, caption=f"Foto N°{idx_f + 1}", width=130)
        with c_com:
            com_f = st.text_input(
                f"Comentario Foto N°{idx_f + 1}",
                key=f"com_foto_{idx_f}",
                placeholder=f"Descripción de la Foto N°{idx_f + 1}...",
            )
            comentarios_fotos.append(com_f)

faltantes = []
if not RUTA_LOGO:
    faltantes.append("logo_svf.png.jpeg")
if not RUTA_FIRMA_SEC:
    faltantes.append("firma_sec.png.jpeg")
if not RUTA_FIRMA_OBRA:
    faltantes.append("firma_obra.png.jpeg")

if faltantes:
    st.warning(f"Falta subir a GitHub para reportes: {', '.join(faltantes)}")

st.markdown("---")

# Lógica estricta de nomenclatura solicitada
if "Dyn1" in grupo_conexion:
    label_at_1, label_at_2, label_at_3 = "AT H1-H2", "AT H2-H3", "AT H3-H1"
    label_bt_1, label_bt_2, label_bt_3 = "BT X1-X0", "BT X2-X0", "BT X3-X0"
    ttr_l1, ttr_l2, ttr_l3 = "H1-H3 / X1-X0", "H2-H1 / X2-X0", "H3-H2 / X3-X0"
else:
    label_at_1, label_at_2, label_at_3 = "AT 1U-1V", "AT 1V-1W", "AT 1W-1U"
    label_bt_1, label_bt_2, label_bt_3 = "BT 2N-2U", "BT 2N-2V", "BT 2N-2W"
    ttr_l1, ttr_l2, ttr_l3 = (
        "1U-1V / 2N-2U",
        "1V-1W / 2N-2V",
        "1W-1U / 2N-2W",
    )

# ==========================================
# 2. PRUEBAS ELÉCTRICAS
# ==========================================
st.subheader("2. Pruebas Eléctricas")

# Razón de Transformación (TTR) con Selector de TAP
st.markdown(
    f"**Razón de Transformación (TTR - Tolerancia: Dif % ≤ 0.5% - {grupo_conexion})**"
)

tap_seleccionado = st.selectbox(
    "Seleccione posición de TAP probada",
    ["TAP 1", "TAP 2", "TAP 3", "TAP 4", "TAP 5"],
    key="in_tap",
)

ttr_cols = st.columns(3)
v1_input = ttr_cols[0].number_input(
    "Tensión Primaria V1 (V)",
    value=13200.0,
    step=10.0,
    format="%.0f",
    key="in_v1",
)
v2_input = ttr_cols[1].number_input(
    "Tensión Secundaria V2 (V)",
    value=400.0,
    step=1.0,
    format="%.0f",
    key="in_v2",
)

rel_nominal = (
    round((v1_input * math.sqrt(3)) / v2_input, 3) if v2_input > 0 else 0.0
)
ttr_cols[2].metric("Relación Nominal Calculada", f"{rel_nominal:.3f}")

ttr_med_cols = st.columns(3)
h1_med = ttr_med_cols[0].number_input(
    f"{ttr_l1} Medido", value=0.000, step=0.001, format="%.3f", key="in_ttr_1"
)
h2_med = ttr_med_cols[1].number_input(
    f"{ttr_l2} Medido", value=0.000, step=0.001, format="%.3f", key="in_ttr_2"
)
h3_med = ttr_med_cols[2].number_input(
    f"{ttr_l3} Medido", value=0.000, step=0.001, format="%.3f", key="in_ttr_3"
)

if rel_nominal > 0:
    dif_h1 = round(((rel_nominal - h1_med) / rel_nominal) * 100, 4)
    dif_h2 = round(((rel_nominal - h2_med) / rel_nominal) * 100, 4)
    dif_h3 = round(((rel_nominal - h3_med) / rel_nominal) * 100, 4)
else:
    dif_h1, dif_h2, dif_h3 = 0.0, 0.0, 0.0

est_ttr_h1 = "Revisar TAP" if abs(dif_h1) > 0.5 else "Aceptable"
est_ttr_h2 = "Revisar TAP" if abs(dif_h2) > 0.5 else "Aceptable"
est_ttr_h3 = "Revisar TAP" if abs(dif_h3) > 0.5 else "Aceptable"

st.write("**Fórmula de Diferencia %:** ((Rel. Nominal - Medido) / Rel. Nominal) * 100")
st.info(
    f"• {ttr_l1} [{tap_seleccionado}]: (({rel_nominal} - {h1_med}) / {rel_nominal}) * 100 = **{dif_h1}%** → **{est_ttr_h1}**\n\n"
    f"• {ttr_l2} [{tap_seleccionado}]: (({rel_nominal} - {h2_med}) / {rel_nominal}) * 100 = **{dif_h2}%** → **{est_ttr_h2}**\n\n"
    f"• {ttr_l3} [{tap_seleccionado}]: (({rel_nominal} - {h3_med}) / {rel_nominal}) * 100 = **{dif_h3}%** → **{est_ttr_h3}**"
)

st.markdown("---")

# Resistencia de los Enrollados (Sin la palabra "lógica" en el encabezado)
st.markdown(
    f"**Resistencia de los Enrollados (Microhmetro) - Configuración {grupo_conexion}**"
)

res_at_cols = st.columns(4)
unidad_at = res_at_cols[0].selectbox(
    "Unidad AT", UNIDADES_OHM, index=1, key="in_u_res_at"
)
res_at_1 = res_at_cols[1].number_input(
    f"{label_at_1} ({unidad_at})",
    value=0.000,
    step=0.001,
    format="%.3f",
    key="in_res_at_1",
)
res_at_2 = res_at_cols[2].number_input(
    f"{label_at_2} ({unidad_at})",
    value=0.000,
    step=0.001,
    format="%.3f",
    key="in_res_at_2",
)
res_at_3 = res_at_cols[3].number_input(
    f"{label_at_3} ({unidad_at})",
    value=0.000,
    step=0.001,
    format="%.3f",
    key="in_res_at_3",
)

res_bt_cols = st.columns(4)
unidad_bt = res_bt_cols[0].selectbox(
    "Unidad BT", UNIDADES_OHM, index=1, key="in_u_res_bt"
)
res_bt_1 = res_bt_cols[1].number_input(
    f"{label_bt_1} ({unidad_bt})",
    value=0.000,
    step=0.001,
    format="%.3f",
    key="in_res_bt_1",
)
res_bt_2 = res_bt_cols[2].number_input(
    f"{label_bt_2} ({unidad_bt})",
    value=0.000,
    step=0.001,
    format="%.3f",
    key="in_res_bt_2",
)
res_bt_3 = res_bt_cols[3].number_input(
    f"{label_bt_3} ({unidad_bt})",
    value=0.000,
    step=0.001,
    format="%.3f",
    key="in_res_bt_3",
)

st.markdown("---")

# Aislación (Megohmetro - Test DAR) con mayor precisión decimal
st.markdown(
    "**Aislación (Megohmetro - Test DAR = Lectura 60s / Lectura 30s)**"
)


def evaluar_dar(valor_dar):
    if valor_dar < 1.0:
        return "Deficiente", "inverse"
    elif valor_dar <= 1.4:
        return "Aceptable", "normal"
    else:
        return "Excelente", "normal"


ais_cols = st.columns(4)
unidad_ais = ais_cols[0].selectbox(
    "Unidad Aislamiento", UNIDADES_OHM, index=6, key="in_u_ais"
)  # Index 6 selecciona TΩ

with ais_cols[1]:
    st.caption("AT - BT (5 kV)")
    dar_at_bt_30 = st.number_input(
        f"AT-BT Inicial 30s ({unidad_ais})",
        value=0.0000,
        step=0.0001,
        format="%.4f",
        key="in_dar_at_bt_30",
    )
    dar_at_bt_60 = st.number_input(
        f"AT-BT Final 60s ({unidad_ais})",
        value=0.0000,
        step=0.0001,
        format="%.4f",
        key="in_dar_at_bt_60",
    )
    dar_at_bt = (
        round(dar_at_bt_60 / dar_at_bt_30, 2) if dar_at_bt_30 > 0 else 0.0
    )
    cond_dar_at_bt, color_at_bt = evaluar_dar(dar_at_bt)
    st.metric(
        "DAR AT-BT",
        f"{dar_at_bt:.2f}",
        delta=cond_dar_at_bt,
        delta_color=color_at_bt,
    )

with ais_cols[2]:
    st.caption("AT - M (5 kV)")
    dar_at_m_30 = st.number_input(
        f"AT-M Inicial 30s ({unidad_ais})",
        value=0.0000,
        step=0.0001,
        format="%.4f",
        key="in_dar_at_m_30",
    )
    dar_at_m_60 = st.number_input(
        f"AT-M Final 60s ({unidad_ais})",
        value=0.0000,
        step=0.0001,
        format="%.4f",
        key="in_dar_at_m_60",
    )
    dar_at_m = (
        round(dar_at_m_60 / dar_at_m_30, 2) if dar_at_m_30 > 0 else 0.0
    )
    cond_dar_at_m, color_at_m = evaluar_dar(dar_at_m)
    st.metric(
        "DAR AT-M",
        f"{dar_at_m:.2f}",
        delta=cond_dar_at_m,
        delta_color=color_at_m,
    )

with ais_cols[3]:
    st.caption("BT - M (500 V)")
    dar_bt_m_30 = st.number_input(
        f"BT-M Inicial 30s ({unidad_ais})",
        value=0.0000,
        step=0.0001,
        format="%.4f",
        key="in_dar_bt_m_30",
    )
    dar_bt_m_60 = st.number_input(
        f"BT-M Final 60s ({unidad_ais})",
        value=0.0000,
        step=0.0001,
        format="%.4f",
        key="in_dar_bt_m_60",
    )
    dar_bt_m = (
        round(dar_bt_m_60 / dar_bt_m_30, 2) if dar_bt_m_30 > 0 else 0.0
    )
    cond_dar_bt_m, color_dar_bt_m = evaluar_dar(dar_bt_m)
    st.metric(
        "DAR BT-M",
        f"{dar_bt_m:.2f}",
        delta=cond_dar_bt_m,
        delta_color=color_dar_bt_m,
    )

st.markdown("---")

# ==========================================
# 3. INSPECCIÓN VISUAL
# ==========================================
st.subheader("3. Inspección Visual")
insp_col1, insp_col2 = st.columns(2)
with insp_col1:
    pintura = st.radio(
        "Pintura", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_pintura"
    )
    empaquetaduras = st.radio(
        "Empaquetaduras",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_empaque",
    )
    aisladores_at = st.radio(
        "Aisladores AT",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_ais_at",
    )
    aisladores_bt = st.radio(
        "Aisladores BT",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_ais_bt",
    )
    termometro = st.radio(
        "Termómetro", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_termom"
    )
    indicador_nivel = st.radio(
        "Indicador de Nivel",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_ind_niv",
    )

with insp_col2:
    valvula = st.radio(
        "Válvula de Drenaje",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_valvula",
    )
    prensas_at = st.radio(
        "Prensas AT",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_prensas_at",
    )
    prensas_bt = st.radio(
        "Prensas BT",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_prensas_bt",
    )
    copete_at = st.radio(
        "Copete AT",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_copete_at",
    )
    copete_bt = st.radio(
        "Copete BT",
        ["Buen Estado", "Regular", "Malo"],
        horizontal=True,
        key="in_copete_bt",
    )
    flanges = st.radio(
        "Flanges", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_flanges"
    )

st.markdown("---")

# ==========================================
# 4. CALIFICACIÓN Y DESTINO (Usado Radio para evitar bugs táctiles)
# ==========================================
st.subheader("4. Calificación y Destino")
c_cal1, c_cal2, c_cal3 = st.columns(3)

with c_cal1:
    st.write("**Condición según Inspección:**")
    st.session_state.in_cal_destino = st.radio(
        "Seleccione estado del equipo",
        ["Reutilizable (REUT)", "Mantención en Taller (MANT)", "Baja (MALO)"],
        key="in_cal_destino_sel",
    )

with c_cal2:
    st.write("**Status de Usuario para Destino:**")
    status_destino = st.selectbox(
        "Destino final",
        [
            "Instalable (INST)",
            "Para reparación (REPA)",
            "Baja por falla (BFAL)",
            "Baja por obsolecencia (BOBS)",
            "Baja por robo (BROB)",
        ],
        key="in_status_destino",
    )

with c_cal3:
    st.write("**Tipo de Mantenimiento Requerido:**")
    st.session_state.in_mant_req = st.radio(
        "Tipo de Mantenimiento",
        ["Mant. correctivo mayor (MCM)", "Mant. preventivo básico (MPB)", "No aplica (NA)"],
        key="in_mant_req_sel",
    )

st.markdown("---")

# ==========================================
# 5. OBSERVACIONES GENERALES (Catálogo extendido)
# ==========================================
st.subheader("5. Observaciones Generales")
st.caption(
    "Presione (+) junto a cada observación predefinida para agregarla:"
)

OPCIONES_OBS_GENERALES = [
    "Se desgasifica el equipo",
    "Se toman muestras de aceite para análisis de laboratorio FQ y CR.",
    "Se realiza apriete de pernos estructurales mediante torque controlado según especificación del fabricante.",
    "Se verifica torque adecuado en conexiones primarias y secundarias.",
    "Se realiza una limpieza general profunda del equipo y aletas de refrigeración.",
    "Se realiza limpieza criogénica o por solvente dieléctrico de los bushings de MT y BT.",
    "Se reemplazan empaquetaduras de gorro y flange de BT.",
    "Se efectúa recambio de pernería corroída por pernería de acero inoxidable.",
    'Condición del equipo (DAR>1) es "Excelente" o "Aceptable".',
    "Transformador en buen estado, apto para seguir funcionando en red.",
]

for idx_opt, texto_opt in enumerate(OPCIONES_OBS_GENERALES):
    c_opt_txt, c_opt_btn = st.columns([6, 1])
    with c_opt_txt:
        st.write(f"• {texto_opt}")
    with c_opt_btn:
        if st.button("(+)", key=f"add_obs_{idx_opt}", help="Agregar a la lista"):
            if texto_opt not in st.session_state.lista_obs_generales:
                st.session_state.lista_obs_generales.append(texto_opt)
                st.rerun()

st.markdown(
    "**Observaciones Generales seleccionadas para este protocolo:**"
)
if st.session_state.lista_obs_generales:
    for idx_sel, item_sel in enumerate(st.session_state.lista_obs_generales):
        c_sel_txt, c_sel_del = st.columns([6, 1])
        with c_sel_txt:
            st.success(f"{idx_sel + 1}. {item_sel}")
        with c_sel_del:
            if st.button("Quitar", key=f"del_obs_{idx_sel}", help="Eliminar de la lista"):
                st.session_state.lista_obs_generales.pop(idx_sel)
                st.rerun()
else:
    st.info(
        "Ninguna observación general agregada aún. Use los botones (+) de arriba."
    )

st.markdown("---")

# ==========================================
# 6. OBSERVACIONES ESPECÍFICAS Y MOTOR DE DIAGNÓSTICO
# ==========================================
st.subheader("6. Observaciones Específicas y Diagnóstico Automático")

observaciones_especificas = st.text_area(
    "Ingrese manualmente observaciones específicas encontradas en terreno (se permite texto extenso):",
    placeholder="Toque aquí para escribir todos los hallazgos críticos observados durante la inspección...",
    height=160,
    key="in_obs_esp",
)


# Motor de diagnóstico automático basado en mediciones
def generar_conclusion_automatica(
    dif_ttr1, dif_ttr2, dif_ttr3, dar_at_bt, dar_at_m, dar_bt_m
):
    problemas = []

    # Revisión TTR
    if abs(dif_ttr1) > 0.5 or abs(dif_ttr2) > 0.5 or abs(dif_ttr3) > 0.5:
        problemas.append(
            f"Desviación en razón de transformación (TTR) fuera de tolerancia (Dif max: {max(abs(dif_ttr1), abs(dif_ttr2), abs(dif_ttr3))}%) en alguna fase, sugiriendo espiras en cortocircuito o desequilibrio interno."
        )

    # Revisión DAR (Aislación)
    if dar_at_bt < 1.0 or dar_at_m < 1.0 or dar_bt_m < 1.0:
        problemas.append(
            "Índice de Absorción Dieléctrica (DAR) deficiente (< 1.0), indicando presencia de humedad o degradación severa en el sistema de aislamiento."
        )

    if problemas:
        conclusion = (
            "DIAGNÓSTICO AUTOMÁTICO: EQUIPO OBSERVADO / FUERA DE SERVICIO.\n"
            + "\n".join([f"- {p}" for p in problemas])
        )
        return conclusion
    else:
        return (
            "DIAGNÓSTICO AUTOMÁTICO: EQUIPO OPERATIVO / APTITUD GENERAL POSITIVA.\n"
            "- Todos los parámetros eléctricos evaluados (TTR y DAR) se encuentran dentro de los rangos de tolerancia permisibles por norma."
        )


if observaciones_especificas:
    st.info("**Diagnóstico Automático Derivado de Mediciones:**")
    conclusion_auto = generar_conclusion_automatica(
        dif_h1, dif_h2, dif_h3, dar_at_bt, dar_at_m, dar_bt_m
    )
    st.write(conclusion_auto)
else:
    conclusion_auto = "Sin observaciones para diagnóstico."

st.markdown("---")

# ==========================================
# BOTÓN GUARDAR REGISTRO Y PERSISTENCIA
# ==========================================
if st.button("Guardar Registro", type="primary", use_container_width=True):
    # Promedio AT corregido a 75 °C (constante cobre = 235)
    prom_res_at = (res_at_1 + res_at_2 + res_at_3) / 3.0
    factor_temp = (
        (235.0 + 75.0) / (235.0 + temp_ambiente)
        if isinstance(temp_ambiente, (int, float))
        else 1.0
    )
    res_at_75 = round(prom_res_at * factor_temp, 4)

    lista_rutas_fotos = []
    if fotos_equipo:
        for i, archivo_foto in enumerate(fotos_equipo[:15]):  # Límite estricto 15
            ext_f = os.path.splitext(archivo_foto.name)[1] or ".jpg"
            ruta_foto = os.path.join(
                CARPETA_FOTOS,
                f"protocolo_{n_protocolo}_foto_{i+1}{ext_f}",
            )
            with open(ruta_foto, "wb") as f:
                f.write(archivo_foto.getbuffer())
            lista_rutas_fotos.append(ruta_foto)

    obs_generales_str = " | ".join(st.session_state.lista_obs_generales)
    comentarios_fotos_str = " | ".join(
        [c.replace("|", "-") for c in comentarios_fotos]
    )

    nuevo_registro = {
        "N° Protocolo": n_protocolo,
        "Fecha": str(fecha_inspeccion),
        "Cliente": cliente,
        "ID Equipo": id_equipo,
        "N° Serie": n_serie,
        "Tipo Instalacion": tipo_instalacion,
        "Grupo Conexion": grupo_conexion,
        "TAP": tap_seleccionado,
        "Temp. Amb (°C)": temp_ambiente,
        "Humedad (%)": humedad,
        "Temp. Líquido (°C)": temp_liquido,
        "Nivel Líquido": nivel_liquido,
        "V1 (V)": v1_input,
        "V2 (V)": v2_input,
        "Rel Nominal": rel_nominal,
        "TTR 1 Med": h1_med,
        "TTR 2 Med": h2_med,
        "TTR 3 Med": h3_med,
        "Dif % 1": dif_h1,
        "Dif % 2": dif_h2,
        "Dif % 3": dif_h3,
        "Est TTR 1": est_ttr_h1,
        "Est TTR 2": est_ttr_h2,
        "Est TTR 3": est_ttr_h3,
        "Unidad AT": unidad_at,
        "Res AT 1": res_at_1,
        "Res AT 2": res_at_2,
        "Res AT 3": res_at_3,
        "Res AT 75C": res_at_75,
        "Unidad BT": unidad_bt,
        "Res BT 1": res_bt_1,
        "Res BT 2": res_bt_2,
        "Res BT 3": res_bt_3,
        "Unidad Aislacion": unidad_ais,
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
        "DIAGNOSTICO_AUTO": conclusion_auto,
        "Observaciones Generales": obs_generales_str,
        "Observaciones Especificas": observaciones_especificas,
        "Rutas Fotos": "|".join(lista_rutas_fotos),
        "Comentarios Fotos": comentarios_fotos_str,
    }

    df_nuevo = pd.DataFrame([nuevo_registro])
    if os.path.exists(ARCHIVO_CSV):
        df_prev = pd.read_csv(ARCHIVO_CSV)
        if list(df_prev.columns) == list(df_nuevo.columns):
            df_nuevo.to_csv(
                ARCHIVO_CSV,
                mode="a",
                header=False,
                index=False,
                encoding="utf-8-sig",
            )
        else:
            df_comb = pd.concat([df_prev, df_nuevo], ignore_index=True)
            df_comb.to_csv(
                ARCHIVO_CSV,
                mode="w",
                header=True,
                index=False,
                encoding="utf-8-sig",
            )
    else:
        df_nuevo.to_csv(
            ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig"
        )

    st.success(
        f"Registro N° {n_protocolo} guardado exitosamente con autodiagnóstico."
    )


class PDFPaginado(FPDF):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fuente_doc = "Arial"

    def footer(self):
        self.set_y(-11)
        self.set_font(self.fuente_doc, "", 7.5)
        self.set_text_color(80, 80, 80)
        self.cell(0, 6, f"Página {self.page_no()} de {{nb}}", align="C")
        self.set_text_color(0, 0, 0)


if os.path.exists(ARCHIVO_CSV):
    st.markdown("---")
    st.subheader("Historial y Descarga de Entregables")
    df_historial = pd.read_csv(ARCHIVO_CSV)
    st.dataframe(df_historial, use_container_width=True)

    ultimo = df_historial.iloc[-1]

    g_conectado = ultimo.get("Grupo Conexion", "Dyn1")
    if "Dyn1" in g_conectado:
        pdf_at_1, pdf_at_2, pdf_at_3 = "AT H1-H2", "AT H2-H3", "AT H3-H1"
        pdf_bt_1, pdf_bt_2, pdf_bt_3 = "BT X1-X0", "BT X2-X0", "BT X3-X0"
        ttr_pdf1, ttr_pdf2, ttr_pdf3 = "H1-H3 / X1-X0", "H2-H1 / X2-X0", "H3-H2 / X3-X0"
    else:
        pdf_at_1, pdf_at_2, pdf_at_3 = "AT 1U-1V", "AT 1V-1W", "AT 1W-1U"
        pdf_bt_1, pdf_bt_2, pdf_bt_3 = "BT 2N-2U", "BT 2N-2V", "BT 2N-2W"
        ttr_pdf1, ttr_pdf2, ttr_pdf3 = (
            "1U-1V / 2N-2U",
            "1V-1W / 2N-2V",
            "1W-1U / 2N-2W",
        )

    # ==========================================================
    # GENERACIÓN DEL PDF OFICIAL (PROPORCIONAL)
    # ==========================================================
    pdf = PDFPaginado(orientation="P", unit="mm", format="A4")
    FUENTE, USA_UNICODE = configurar_fuente_unicode(pdf)
    pdf.fuente_doc = FUENTE

    pdf.alias_nb_pages()
    pdf.set_margins(left=10, top=7.5, right=10)
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()

    COLOR_FONDO_AZUL = (220, 230, 242)
    COLOR_TEXTO_NAVY = (20, 52, 100)

    SALTO_SECCION = 4.0
    ALTO_TITULO = 5.0

    def txt(valor):
        return limpiar_texto(valor, USA_UNICODE)

    y_header = pdf.get_y()
    if RUTA_LOGO:
        box_w, box_h = 36, 22
        pdf.rect(10, y_header, box_w, box_h)
        try:
            with Image.open(RUTA_LOGO) as im_logo:
                w_px, h_px = im_logo.size
            ratio = w_px / h_px if h_px > 0 else 1.0
            max_w, max_h = 32.0, 19.0
            logo_h = max_h if (max_w / max_h) > ratio else max_w / ratio
            logo_w = logo_h * ratio if (max_w / max_h) > ratio else max_w
        except Exception:
            logo_w, logo_h = 22.0, 19.0

        logo_x = 10 + (box_w - logo_w) / 2.0
        logo_y = y_header + (box_h - logo_h) / 2.0
        pdf.image(RUTA_LOGO, x=logo_x, y=logo_y, w=logo_w, h=logo_h)

        pdf.set_xy(10 + box_w, y_header)
        pdf.set_font(FUENTE, "B", 10.5)
        pdf.cell(
            190 - box_w,
            12,
            txt=txt(
                f"PROTOCOLO DE MEDICIÓN N°{ultimo.get('N° Protocolo', '')} - DIAGNÓSTICO DE TRANSFORMADOR"
            ),
            border=1,
            ln=True,
            align="C",
        )
        pdf.set_x(10 + box_w)
        pdf.set_font(FUENTE, "", 8.2)
        pdf.cell(
            190 - box_w,
            10,
            txt="SVF INGENIERÍA ELÉCTRICA E INDUSTRIAL | RUT: 76.251.578-4",
            border=1,
            ln=True,
            align="C",
        )
    else:
        pdf.set_font(FUENTE, "B", 12)
        pdf.cell(
            190,
            11,
            txt=txt(
                f"PROTOCOLO DE MEDICIÓN N°{ultimo.get('N° Protocolo', '')}"
            ),
            border=1,
            ln=True,
            align="C",
        )

    pdf.ln(SALTO_SECCION)

    # 1. IDENTIFICACIÓN
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.set_fill_color(*COLOR_FONDO_AZUL)
    pdf.cell(
        190,
        ALTO_TITULO,
        txt=" 1. IDENTIFICACIÓN / INFORMACIÓN GENERAL",
        border=1,
        ln=True,
        fill=True,
    )
    pdf.set_font(FUENTE, "", 7.8)

    h_id = 4.2
    pdf.cell(40, h_id, "Cliente / Marca:", border=1)
    pdf.cell(
        150,
        h_id,
        txt(f"{ultimo.get('Cliente', '')} / {marca_equipo}"),
        border=1,
        ln=True,
    )

    pdf.cell(40, h_id, "ID / N° Serie:", border=1)
    pdf.cell(
        75,
        h_id,
        txt(
            f"{ultimo.get('ID Equipo', '')} ({ultimo.get('N° Serie', '')})"
        ),
        border=1,
    )
    pdf.cell(35, h_id, "Potencia (kVA):", border=1)
    pdf.cell(40, h_id, txt(str(potencia_trafo)), border=1, ln=True)

    pdf.cell(40, h_id, "Grupo Conexión:", border=1)
    pdf.cell(55, h_id, txt(ultimo.get("Grupo Conexion", "")), border=1)
    pdf.cell(30, h_id, "Enfriamiento:", border=1)
    pdf.cell(65, h_id, txt(refrigeracion), border=1, ln=True)

    pdf.cell(40, h_id, "Fecha / Lugar:", border=1)
    pdf.cell(
        55,
        h_id,
        txt(
            f"{ultimo.get('Fecha', '')} - {ultimo.get('Lugar Inspección', '')}"
        ),
        border=1,
    )
    pdf.cell(30, h_id, "TAP Asociado:", border=1)
    pdf.cell(65, h_id, txt(ultimo.get("TAP", "")), border=1, ln=True)

    pdf.cell(40, h_id, "T. Amb. (°C) / Humedad:", border=1)
    pdf.cell(55, h_id, txt(f"{temp_ambiente} °C / {humedad}%"), border=1)
    pdf.cell(30, h_id, "Líquido / Nivel:", border=1)
    pdf.cell(
        65, h_id, txt(f"{temp_liquido} °C / {nivel_liquido}"), border=1, ln=True
    )
    pdf.ln(SALTO_SECCION)

    # 2. PRUEBAS ELÉCTRICAS
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.cell(190, ALTO_TITULO, txt=" 2. PRUEBAS ELÉCTRICAS", border=1, ln=True, fill=True)

    h_pr = 4.2
    pdf.set_font(FUENTE, "B", 7.6)
    pdf.cell(
        190,
        h_pr,
        txt=txt(
            f" Razón de Transformación (TTR - {ultimo.get('TAP', '')} - Dif % ≤ 0.5% - {g_conectado})"
        ),
        border=1,
        ln=True,
    )
    pdf.set_font(FUENTE, "", 6.9)
    pdf.cell(20, h_pr, "Rel. Nom", border=1, align="C")
    pdf.cell(30, h_pr, f"{ttr_pdf1} Med", border=1, align="C")
    pdf.cell(28, h_pr, "%Dif / Est", border=1, align="C")
    pdf.cell(30, h_pr, f"{ttr_pdf2} Med", border=1, align="C")
    pdf.cell(28, h_pr, "%Dif / Est", border=1, align="C")
    pdf.cell(30, h_pr, f"{ttr_pdf3} Med", border=1, align="C")
    pdf.cell(24, h_pr, "%Dif / Est", border=1, align="C", ln=True)

    pdf.cell(20, h_pr, str(ultimo.get("Rel Nominal", "")), border=1, align="C")
    pdf.cell(30, h_pr, str(ultimo.get("TTR 1 Med", "")), border=1, align="C")
    pdf.cell(
        28,
        h_pr,
        txt(f"{ultimo.get('Dif % 1', '')}% ({ultimo.get('Est TTR 1', '')})"),
        border=1,
        align="C",
    )
    pdf.cell(30, h_pr, str(ultimo.get("TTR 2 Med", "")), border=1, align="C")
    pdf.cell(
        28,
        h_pr,
        txt(f"{ultimo.get('Dif % 2', '')}% ({ultimo.get('Est TTR 2', '')})"),
        border=1,
        align="C",
    )
    pdf.cell(30, h_pr, str(ultimo.get("TTR 3 Med", "")), border=1, align="C")
    pdf.cell(
        24,
        h_pr,
        txt(f"{ultimo.get('Dif % 3', '')}% ({ultimo.get('Est TTR 3', '')})"),
        border=1,
        align="C",
        ln=True,
    )

    # Resistencias (Sin palabra lógica)
    u_at, u_bt = ultimo.get("Unidad AT", "mΩ"), ultimo.get("Unidad BT", "mΩ")
    pdf.set_font(FUENTE, "B", 7.6)
    pdf.cell(
        190,
        h_pr,
        txt=" Resistencia de los Enrollados (Microhmetro)",
        border=1,
        ln=True,
    )
    pdf.set_font(FUENTE, "", 6.9)
    pdf.cell(
        48,
        h_pr,
        txt(f"{pdf_at_1}: {ultimo.get('Res AT 1', '')} {u_at}"),
        border=1,
    )
    pdf.cell(
        47,
        h_pr,
        txt(f"{pdf_at_2}: {ultimo.get('Res AT 2', '')} {u_at}"),
        border=1,
    )
    pdf.cell(
        48,
        h_pr,
        txt(f"{pdf_at_3}: {ultimo.get('Res AT 3', '')} {u_at}"),
        border=1,
    )
    pdf.cell(
        47,
        h_pr,
        txt(f"75°C: {ultimo.get('Res AT 75C', '')} {u_at}"),
        border=1,
        ln=True,
    )

    pdf.cell(
        63, h_pr, txt(f"{pdf_bt_1}: {ultimo.get('Res BT 1', '')} {u_bt}"), border=1
    )
    pdf.cell(
        63, h_pr, txt(f"{pdf_bt_2}: {ultimo.get('Res BT 2', '')} {u_bt}"), border=1
    )
    pdf.cell(
        64, h_pr, txt(f"{pdf_bt_3}: {ultimo.get('Res BT 3', '')} {u_bt}"), border=1, ln=True
    )

    # Aislación (Mayor precisión)
    u_ais = ultimo.get("Unidad Aislacion", "GΩ")
    pdf.set_font(FUENTE, "B", 7.6)
    pdf.cell(
        190,
        h_pr,
        txt=txt(
            f" Aislación (Megohmetro en {u_ais} - DAR <1 Deficiente | 1-1.4 Aceptable | >1.4 Excelente)"
        ),
        border=1,
        ln=True,
    )
    pdf.set_font(FUENTE, "", 6.9)
    pdf.cell(45, h_pr, "Circuito", border=1)
    pdf.cell(35, h_pr, "Inicial (30 s)", border=1, align="C")
    pdf.cell(35, h_pr, "Final (60 s)", border=1, align="C")
    pdf.cell(30, h_pr, "Índice DAR", border=1, align="C")
    pdf.cell(45, h_pr, "Condición Aislamiento", border=1, align="C", ln=True)

    for circuito, p30, p60, pdar, pest in [
        ("AT - BT (5 kV)", "AT-BT 30s", "AT-BT 60s", "DAR AT-BT", "Estado DAR AT-BT"),
        ("AT - M (5 kV)", "AT-M 30s", "AT-M 60s", "DAR AT-M", "Estado DAR AT-M"),
        ("BT - M (500 V)", "BT-M 30s", "BT-M 60s", "DAR BT-M", "Estado DAR BT-M"),
    ]:
        pdf.set_text_color(0, 0, 0)
        pdf.cell(45, h_pr, circuito, border=1)
        pdf.cell(35, h_pr, txt(f"{ultimo.get(p30, '')} {u_ais}"), border=1, align="C")
        pdf.cell(35, h_pr, txt(f"{ultimo.get(p60, '')} {u_ais}"), border=1, align="C")
        pdf.cell(30, h_pr, str(ultimo.get(pdar, "")), border=1, align="C")

        estado_txt = txt(ultimo.get(pest, ""))
        pdf.set_text_color(200, 0, 0) if estado_txt == "Deficiente" else pdf.set_text_color(0, 130, 0)
        pdf.set_font(FUENTE, "B", 6.9)
        pdf.cell(45, h_pr, estado_txt, border=1, align="C", ln=True)
        pdf.set_font(FUENTE, "", 6.9)
        pdf.set_text_color(0, 0, 0)
    pdf.ln(SALTO_SECCION)

    # 3. INSPECCIÓN VISUAL
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.cell(190, ALTO_TITULO, txt=" 3. INSPECCIÓN VISUAL", border=1, ln=True, fill=True)
    pdf.set_font(FUENTE, "", 7.4)

    insp_items = [
        ("Pintura", "Pintura", "Válvula de drenaje", "Válvula Drenaje"),
        ("Empaquetaduras", "Empaquetaduras", "Prensas AT", "Prensas AT"),
        ("Aisladores AT", "Aisladores AT", "Prensas BT", "Prensas BT"),
        ("Aisladores BT", "Aisladores BT", "Copete AT", "Copete AT"),
        ("Termómetro", "Termómetro", "Copete BT", "Copete BT"),
        ("Indicador de Nivel", "Indicador Nivel", "Flanges", "Flanges"),
    ]
    for l1, k1, l2, k2 in insp_items:
        pdf.cell(35, 4.2, txt(l1), border=1)
        pdf.cell(60, 4.2, txt(ultimo.get(k1, "")), border=1)
        pdf.cell(35, 4.2, txt(l2), border=1)
        pdf.cell(60, 4.2, txt(ultimo.get(k2, "")), border=1, ln=True)
    pdf.ln(SALTO_SECCION)

    # 4 & 5. OBSERVACIONES GENERALES Y ESPECÍFICAS + DIAGNÓSTICO
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.cell(
        190,
        ALTO_TITULO,
        txt=" 4. OBSERVACIONES GENERALES, ESPECÍFICAS Y DIAGNÓSTICO",
        border=1,
        ln=True,
        fill=True,
    )
    pdf.set_font(FUENTE, "", 7.3)

    obs_gen_raw = str(ultimo.get("Observaciones Generales", ""))
    obs_esp_raw = str(ultimo.get("Observaciones Especificas", ""))
    diag_auto_raw = str(ultimo.get("DIAGNOSTICO_AUTO", ""))

    texto_completo = (
        f"OBSERVACIONES GENERALES:\n{obs_gen_raw}\n\n"
        f"OBSERVACIONES ESPECÍFICAS:\n{obs_esp_raw}\n\n{diag_auto_raw}"
    )

    y_obs = pdf.get_y()
    pdf.set_xy(11, y_obs + 1.0)
    pdf.multi_cell(188, 4.0, txt(texto_completo), border=0, align="L")
    h_obs_box = max(pdf.get_y() - y_obs + 2.0, 35.0)  # Ajuste proporcional
    pdf.rect(10, y_obs, 190, h_obs_box)
    pdf.set_y(y_obs + h_obs_box)
    pdf.ln(SALTO_SECCION)

    # 6. CALIFICACIÓN Y DESTINO
    pdf.set_font(FUENTE, "B", 7.4)
    pdf.cell(95, 4.2, "Calificación / Status:", border=1, fill=True)
    pdf.cell(95, 4.2, "Tipo de Mantenimiento Requerido:", border=1, fill=True, ln=True)

    pdf.set_font(FUENTE, "", 7.3)
    pdf.cell(
        95,
        4.2,
        txt(
            f"{ultimo.get('Condición según Inspección', '')} -> {ultimo.get('Status de Usuario para Destino', '')}"
        ),
        border=1,
    )
    pdf.cell(
        95,
        4.2,
        txt(ultimo.get('Tipo de Mantenimiento Requerido', '')),
        border=1,
        ln=True,
    )

    # 7. BLOQUE FIRMAS
    if pdf.get_y() + 41.5 > 285:
        pdf.add_page()
        pdf.set_y(243)
    elif pdf.get_y() < 243:
        pdf.set_y(243)
    else:
        pdf.ln(2.5)

    y_firma = pdf.get_y()
    firma_sec_procesada = procesar_firma(RUTA_FIRMA_SEC)
    firma_obra_procesada = procesar_firma(RUTA_FIRMA_OBRA)

    if firma_sec_procesada:
        pdf.image(firma_sec_procesada, x=36, y=y_firma, w=34, h=15.5)
    if firma_obra_procesada:
        pdf.image(firma_obra_procesada, x=131, y=y_firma, w=38, h=15.5)

    pdf.ln(16.5)
    pdf.set_font(FUENTE, "B", 7.8)
    pdf.cell(95, 3.6, txt="Ingeniero Eléctrico Aut. SEC, clase A", align="C")
    pdf.cell(
        95, 3.6, txt="Ingeniero a Cargo de la Obra - SVF", align="C", ln=True
    )
    pdf.set_font(FUENTE, "", 7.3)
    pdf.cell(95, 3.6, txt="RUT: 10.865.479-1", align="C")
    pdf.cell(95, 3.6, txt="SVF INGENIERÍA ELECT. E INDUST.", align="C", ln=True)
    pdf.ln(2.0)

    pdf.set_font(FUENTE, "", 6.8)
    pdf.cell(
        95, 4.1, "ELABORADO POR: Sr. Santiago Vásquez Fuentealba", border=1
    )
    pdf.cell(30, 4.1, "DPTO.: ELECT/PREV.", border=1)
    pdf.cell(
        65,
        4.1,
        txt(f"APLICABLE A: {str(ultimo.get('Cliente', ''))[:28]}"),
        border=1,
        ln=True,
    )
    pdf.cell(
        95, 4.1, "REVISADO / APROBADO: SVF INGENIERÍA ELÉCTRICA", border=1
    )
    pdf.cell(30, 4.1, "REV.: 4", border=1)
    pdf.cell(65, 4.1, txt(f"FECHA: {ultimo.get('Fecha', '')}"), border=1, ln=True)

    pdf.set_fill_color(*COLOR_FONDO_AZUL)
    pdf.set_text_color(*COLOR_TEXTO_NAVY)
    pdf.set_font(FUENTE, "B", 7.8)
    pdf.cell(
        190,
        5.3,
        txt="Contacto: celular: +56994409694  |  email: svasquez@svfingenieria.cl  |  www.svfingenieria.cl",
        border=1,
        ln=True,
        align="C",
        fill=True,
    )
    pdf.set_text_color(0, 0, 0)

    # ANEXO FOTOGRÁFICO
    rutas_fotos_str = str(ultimo.get("Rutas Fotos", ""))
    comentarios_fotos_raw = str(ultimo.get("Comentarios Fotos", ""))
    if rutas_fotos_str and rutas_fotos_str != "nan":
        fotos_validas = [
            r for r in rutas_fotos_str.split("|") if r and os.path.exists(r)
        ]
        lista_coms = (
            comentarios_fotos_raw.split(" | ")
            if (comentarios_fotos_raw and comentarios_fotos_raw != "nan")
            else []
        )

        if fotos_validas:
            pdf.set_auto_page_break(auto=True, margin=14)
            pdf.add_page()
            pdf.set_fill_color(*COLOR_FONDO_AZUL)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font(FUENTE, "B", 10)
            pdf.cell(
                190,
                7,
                txt=txt(
                    f"ANEXO FOTOGRÁFICO - PROTOCOLO N°{ultimo.get('N° Protocolo', '')}"
                ),
                border=1,
                ln=True,
                align="C",
                fill=True,
            )
            pdf.ln(4)

            x_positions = [12, 108]
            y_fila_actual = pdf.get_y()

            for idx, ruta_f in enumerate(fotos_validas):
                col_idx = idx % 2
                if col_idx == 0 and idx > 0:
                    y_fila_actual += 78
                    if y_fila_actual > 205:
                        pdf.add_page()
                        y_fila_actual = pdf.get_y()

                x_actual = x_positions[col_idx]
                comentario_actual = (
                    lista_coms[idx].strip()
                    if idx < len(lista_coms) and lista_coms[idx].strip()
                    else "Sin comentario."
                )

                pdf.rect(x_actual, y_fila_actual, 90, 74)
                pdf.set_xy(x_actual, y_fila_actual)
                pdf.set_font(FUENTE, "B", 8)
                pdf.cell(
                    90, 5, f"FOTO N°{idx + 1}", border=1, align="C", fill=True
                )

                pdf.image(
                    ruta_f,
                    x=x_actual + 5,
                    y=y_fila_actual + 6.5,
                    w=80,
                    h=52,
                )

                pdf.set_xy(x_actual + 1.5, y_fila_actual + 60)
                pdf.set_font(FUENTE, "", 7)
                pdf.multi_cell(
                    87,
                    3.5,
                    txt(f"Obs: {comentario_actual}")[:115],
                    align="L",
                )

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
            data=df_historial.to_csv(index=False, encoding="utf-8-sig").encode(
                "utf-8-sig"
            ),
            file_name="registros_svf.csv",
            mime="text/csv",
        )