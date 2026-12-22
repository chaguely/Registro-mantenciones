import io
import math
import os
from datetime import date

import pandas as pd
import streamlit as st
from fpdf import FPDF
from PIL import Image

# ==============================================================================
# CONFIGURACIÓN INICIAL DE PÁGINA Y ESTILOS PARA TABLET
# ==============================================================================
st.set_page_config(
    page_title="Protocolo Transformadores - SVF Ingeniería",
    layout="wide",
)

# CSS personalizado para mejorar la interacción táctil en tablets (botones y radios más grandes)
st.markdown(
    """
    <style>
    div[role="radiogroup"] label {
        padding: 8px 14px !important;
        margin-right: 10px !important;
        margin-bottom: 6px !important;
        border: 1px solid #d0d7de;
        border-radius: 8px;
        background-color: #f8f9fa;
        font-size: 15px !important;
    }
    div[role="radiogroup"] input[type="radio"] {
        transform: scale(1.35);
        margin-right: 8px;
    }
    .stButton > button {
        min-height: 44px;
        font-size: 15px !important;
        font-weight: 600 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Protocolo de Medición y Diagnóstico - SVF Ingeniería")
st.markdown("---")

# ==============================================================================
# CONSTANTES Y DIRECTORIOS
# ==============================================================================
ARCHIVO_CSV = "registros_transformadores.csv"
CARPETA_FOTOS = "fotos_equipo"

if not os.path.exists(CARPETA_FOTOS):
    os.makedirs(CARPETA_FOTOS)

# Inicialización segura de estado (solo para listas dinámicas; Streamlit persiste widgets con key=)
if "lista_obs_generales" not in st.session_state:
    st.session_state.lista_obs_generales = []

# Escala completa de resistencias incluyendo Teraohm (TΩ)
UNIDADES_OHM = ["µΩ", "mΩ", "Ω", "kΩ", "MΩ", "GΩ", "TΩ"]

# Catálogo ampliado de observaciones generales de mantenimiento
OPCIONES_OBS_GENERALES = [
    "Se desgasifica el equipo.",
    "Se toman muestras de aceite dieléctrico para análisis de laboratorio (Fisicoquímico y Cromatografía de Gases).",
    "Se realiza apriete de pernos estructurales mediante torque controlado según especificación del fabricante.",
    "Se verifica y aplica torque adecuado en conexiones primarias (MT) y secundarias (BT).",
    "Se realiza limpieza general profunda del estanque, cubierta y aletas/radiadores de refrigeración.",
    "Se realiza limpieza con solvente dieléctrico de los bushings de Media Tensión (MT) y Baja Tensión (BT).",
    "Se reemplazan empaquetaduras de gorro y flange de Baja Tensión (BT).",
    "Se reemplazan empaquetaduras de bushings de Media Tensión (MT).",
    "Se efectúa recambio de pernería corroída por pernería nueva de acero inoxidable.",
    "Inspección y limpieza de respirador de sílica gel (reactivación o reemplazo por saturación).",
    "Verificación y prueba funcional de relé Buchholz y válvula de alivio de sobrepresión.",
    "Aplicación de pintura anticorrosiva de retoque en zonas con óxido superficial en chasis y base.",
    "Se verifica nivel de aceite y estanqueidad en visor/indicador de nivel magnético.",
    "Revisión, limpieza y torqueo de bornes de puesta a tierra de protección y servicio.",
    "Verificación de funcionamiento de termómetro de aceite/enrollado y contactos de alarma/disparo.",
    "Limpieza interna con solvente dieléctrico de gabinetes/compartimientos de MT y BT.",
    "Cambio de empaquetaduras en registros de inspección y válvulas de drenaje/muestreo.",
    "Verificación de estado y apriete en prensaestopas de cables de control y fuerza.",
    "Prueba de aislamiento en circuitos auxiliares de control y señalización (Megado a 500 V).",
    "Verificación de sellado en pasacables y cubiertas para evitar ingreso de humedad o fauna.",
    "Se verifica operación mecánica y correcta posición del conmutador de derivaciones (TAP) sin carga.",
    "Se comprueba ausencia de fugas activas de líquido aislante en radiadores, válvulas y soldaduras.",
    'Condición de aislamiento del equipo (DAR > 1.0) calificada como "Aceptable" o "Excelente".',
    "Transformador en buen estado operativo general, apto para continuar en servicio.",
]


# ==============================================================================
# FUNCIONES AUXILIARES (IMÁGENES, FUENTES UNICODE Y DIAGNÓSTICO)
# ==============================================================================
def buscar_imagen(base_name: str):
    """Busca imágenes corporativas aceptando extensiones estándar o dobles."""
    for ext in [".png.jpeg", ".png", ".jpg", ".jpeg"]:
        ruta = base_name + ext
        if os.path.exists(ruta):
            return ruta
    return None


def procesar_firma(ruta_img: str):
    """Elimina fondo blanco/gris claro de la firma y retorna buffer PNG transparente."""
    if not ruta_img or not os.path.exists(ruta_img):
        return None
    try:
        img = Image.open(ruta_img).convert("RGBA")
        datos = img.getdata()
        nuevos_datos = [
            (255, 255, 255, 0) if (r > 200 and g > 200 and b > 200) else (r, g, b, a)
            for r, g, b, a in datos
        ]
        img.putdata(nuevos_datos)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
    except Exception:
        return ruta_img


def configurar_fuente_unicode(pdf_obj: FPDF):
    """Carga fuente TrueType con soporte Unicode (µ, Ω, ≤) si está disponible en el sistema."""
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


def limpiar_texto(texto, soporta_unicode: bool = True) -> str:
    """Normaliza cadenas para FPDF evitando errores de codificación latin-1."""
    if pd.isna(texto):
        return ""
    s = str(texto)
    if soporta_unicode:
        return s
    s = s.replace("Ω", "Ohm").replace("µ", "u").replace("≤", "<=").replace("°", " ")
    return s.encode("latin-1", "replace").decode("latin-1")


def obtener_etiquetas_conexion(grupo: str):
    """
    Retorna las etiquetas de bornas según el grupo de conexión seleccionado.
    Evalúa 'Dyn11' primero para evitar coincidencia parcial con 'Dyn1'.
    """
    if "Dyn11" in str(grupo):
        # Grupo Dyn11: Primario 1U-1V-1W / Secundario 2N-2U-2V-2W
        at_labels = ("AT 1U-1V", "AT 1V-1W", "AT 1W-1U")
        bt_labels = ("BT 2N-2U", "BT 2N-2V", "BT 2N-2W")
        ttr_labels = ("1U-1V / 2N-2U", "1V-1W / 2N-2V", "1W-1U / 2N-2W")
    else:
        # Grupo Dyn1: Primario H1-H2-H3 / Secundario X1-X2-X3-X0
        at_labels = ("AT H1-H2", "AT H2-H3", "AT H3-H1")
        bt_labels = ("BT X1-X0", "BT X2-X0", "BT X3-X0")
        ttr_labels = ("H1-H2 / X1-X0", "H2-H3 / X2-X0", "H3-H1 / X3-X0")
    return at_labels, bt_labels, ttr_labels


def evaluar_dar(valor_dar: float):
    """Evalúa el Índice de Absorción Dieléctrica (DAR = R60s / R30s)."""
    if valor_dar <= 0.0:
        return "Sin Medición", "off"
    if valor_dar < 1.0:
        return "Deficiente", "inverse"
    if valor_dar <= 1.4:
        return "Aceptable", "normal"
    return "Excelente", "normal"


def generar_conclusion_automatica(
    dif1: float,
    dif2: float,
    dif3: float,
    dar_at_bt: float,
    dar_at_m: float,
    dar_bt_m: float,
    h1_med: float,
    h2_med: float,
    h3_med: float,
) -> str:
    """Genera una conclusión técnica automática a partir de las pruebas eléctricas."""
    problemas = []
    mediciones_ttr = any(v > 0 for v in [h1_med, h2_med, h3_med])
    mediciones_dar = any(v > 0 for v in [dar_at_bt, dar_at_m, dar_bt_m])

    if not mediciones_ttr and not mediciones_dar:
        return (
            "DIAGNÓSTICO AUTOMÁTICO: PENDIENTE DE MEDICIONES.\n"
            "- Ingrese valores en TTR y/o Aislación (DAR) para emitir un veredicto técnico automático."
        )

    if mediciones_ttr:
        max_dif = max(abs(dif1), abs(dif2), abs(dif3))
        if max_dif > 0.5:
            problemas.append(
                f"Razón de transformación (TTR) fuera de tolerancia normativa (±0.5%), "
                f"con desviación máxima de {max_dif:.4f}%. Se recomienda verificar posición de TAP "
                f"o revisar posibles espiras en cortocircuito."
            )

    if mediciones_dar:
        circuitos_bajos = []
        if 0 < dar_at_bt < 1.0:
            circuitos_bajos.append(f"AT-BT ({dar_at_bt:.2f})")
        if 0 < dar_at_m < 1.0:
            circuitos_bajos.append(f"AT-M ({dar_at_m:.2f})")
        if 0 < dar_bt_m < 1.0:
            circuitos_bajos.append(f"BT-M ({dar_bt_m:.2f})")
        if circuitos_bajos:
            problemas.append(
                f"Índice de Absorción Dieléctrica (DAR) deficiente (< 1.0) en: "
                f"{', '.join(circuitos_bajos)}. Indica presencia de humedad o degradación del aislamiento."
            )

    if problemas:
        return (
            "DIAGNÓSTICO AUTOMÁTICO: EQUIPO OBSERVADO / REQUIERE REVISIÓN.\n"
            + "\n".join([f"- {p}" for p in problemas])
        )

    return (
        "DIAGNÓSTICO AUTOMÁTICO: EQUIPO OPERATIVO / APTITUD ELÉCTRICA CONFORME.\n"
        "- Los parámetros eléctricos medidos (TTR dentro de ±0.5% y DAR ≥ 1.0) "
        "cumplen con los criterios de aceptación para operación en servicio."
    )


RUTA_LOGO = buscar_imagen("logo_svf")
RUTA_FIRMA_SEC = buscar_imagen("firma_sec")
RUTA_FIRMA_OBRA = buscar_imagen("firma_obra")

# ==============================================================================
# 1. IDENTIFICACIÓN Y CONDICIONES DEL EQUIPO
# ==============================================================================
st.subheader("1. Identificación y Condiciones del Equipo")

col1, col2, col3, col4 = st.columns(4)
with col1:
    n_protocolo = st.text_input("N° Protocolo", placeholder="Ej: 479", key="in_protocolo")
    cliente = st.text_input("Cliente", placeholder="Ej: DP WORLD LIRQUEN S.A.", key="in_cliente")
with col2:
    id_equipo = st.text_input("ID / Ubicación del Equipo", placeholder="Ej: Transformador N°14", key="in_id")
    n_serie = st.text_input("N° de Serie", placeholder="Ej: 27693", key="in_serie")
with col3:
    fecha_inspeccion = st.date_input("Fecha de Inspección", value=date.today(), key="in_fecha")
    temp_ambiente = st.number_input("Temp. Ambiente (°C)", value=20.0, step=0.1, format="%.1f", key="in_temp_amb")
with col4:
    humedad = st.number_input("Humedad (%)", value=50.0, step=0.1, format="%.1f", key="in_humedad")
    potencia_trafo = st.text_input("Potencia (kVA)", placeholder="Ej: 500", key="in_potencia")

# Consulta inicial de tipo de enfriamiento antes de pedir datos de líquido
refrigeracion = st.radio(
    "Tipo de Transformador (Enfriamiento / Aislamiento)",
    ["Sumergido en Líquido", "Seco / Encapsulado"],
    key="in_refrigeracion",
    horizontal=True,
)

if refrigeracion == "Sumergido en Líquido":
    c_liq1, c_liq2, c_liq3 = st.columns(3)
    tipo_liquido = c_liq1.selectbox(
        "Tipo de Líquido Aislante / Refrigerante",
        [
            "Aceite Mineral",
            "Aceite Vegetal / Éster Natural (FR3)",
            "Éster Sintético (Midel)",
            "Fluido de Silicona",
            "Otro Refrigerante",
        ],
        key="in_tipo_liq",
    )
    temp_liquido = c_liq2.number_input(
        "Temp. Líquido (°C)", value=30.0, step=0.1, format="%.1f", key="in_temp_liq"
    )
    nivel_liquido = c_liq3.text_input(
        "Nivel de Líquido", placeholder="Ej: Normal", key="in_nivel_liq"
    )
else:
    tipo_liquido = "N/A (Seco)"
    temp_liquido = "N/A"
    nivel_liquido = "N/A"

c_lug1, c_lug2 = st.columns(2)
with c_lug1:
    lugar_inspeccion = st.selectbox(
        "Lugar de Inspección", ["Terreno", "Taller", "Almacén", "Contratista"], key="in_lugar"
    )
    tipo_instalacion = st.selectbox(
        "Tipo de Instalación", ["Aérea", "Subterránea", "Bajo Techo"], key="in_instalacion"
    )
with c_lug2:
    marca_equipo = st.text_input("Marca del Equipo", placeholder="Ej: Schaffner, Rhona", key="in_marca")
    grupo_conexion = st.selectbox(
        "Grupo de Conexión",
        ["Dyn1 (Tipo H-X)", "Dyn11 (Tipo U-V-W-N)"],
        key="in_grupo_conexion",
    )

st.markdown("---")

# ==============================================================================
# REGISTRO FOTOGRÁFICO MASIVO (HASTA 15 FOTOS)
# ==============================================================================
st.subheader("Registro Fotográfico del Equipo (Carga masiva - Máx. 15 fotos)")
fotos_equipo = st.file_uploader(
    "Seleccione simultáneamente hasta 15 fotografías del equipo:",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
    key="in_fotos",
)

comentarios_fotos = []
if fotos_equipo:
    if len(fotos_equipo) > 15:
        st.warning("Se seleccionaron más de 15 fotos. Solo se procesarán las primeras 15.")
    st.markdown("**Comentarios por fotografía adjunta:**")
    for idx_f, foto_up in enumerate(fotos_equipo[:15]):
        c_img, c_com = st.columns([1, 3])
        with c_img:
            st.image(foto_up, caption=f"Foto N°{idx_f + 1}", width=130)
        with c_com:
            com_f = st.text_input(
                f"Comentario Foto N°{idx_f + 1}",
                key=f"com_foto_{idx_f}",
                placeholder=f"Descripción o hallazgo de la Foto N°{idx_f + 1}...",
            )
            comentarios_fotos.append(com_f)

faltantes = []
if not RUTA_LOGO:
    faltantes.append("logo_svf")
if not RUTA_FIRMA_SEC:
    faltantes.append("firma_sec")
if not RUTA_FIRMA_OBRA:
    faltantes.append("firma_obra")
if faltantes:
    st.warning(f"Archivos de imagen corporativa no encontrados en el repositorio: {', '.join(faltantes)}")

st.markdown("---")

# Obtener etiquetas dinámicas según grupo de conexión
(label_at_1, label_at_2, label_at_3), (label_bt_1, label_bt_2, label_bt_3), (ttr_l1, ttr_l2, ttr_l3) = (
    obtener_etiquetas_conexion(grupo_conexion)
)

# ==============================================================================
# 2. PRUEBAS ELÉCTRICAS
# ==============================================================================
st.subheader("2. Pruebas Eléctricas")

# --- 2.1 Razón de Transformación (TTR) ---
st.markdown(f"**Razón de Transformación (TTR - Tolerancia: Dif % ≤ 0.5% - {grupo_conexion})**")

tap_seleccionado = st.selectbox(
    "Posición de TAP probada",
    ["TAP 1", "TAP 2", "TAP 3", "TAP 4", "TAP 5"],
    key="in_tap",
)

ttr_cols = st.columns(3)
v1_input = ttr_cols[0].number_input("Tensión Primaria V1 (V)", value=13200.0, step=10.0, format="%.0f", key="in_v1")
v2_input = ttr_cols[1].number_input("Tensión Secundaria V2 (V)", value=400.0, step=1.0, format="%.0f", key="in_v2")
rel_nominal = round((v1_input * math.sqrt(3)) / v2_input, 3) if v2_input > 0 else 0.0
ttr_cols[2].metric("Relación Nominal Calculada", f"{rel_nominal:.3f}")

ttr_med_cols = st.columns(3)
h1_med = ttr_med_cols[0].number_input(f"{ttr_l1} Medido", value=0.000, step=0.001, format="%.3f", key="in_ttr_1")
h2_med = ttr_med_cols[1].number_input(f"{ttr_l2} Medido", value=0.000, step=0.001, format="%.3f", key="in_ttr_2")
h3_med = ttr_med_cols[2].number_input(f"{ttr_l3} Medido", value=0.000, step=0.001, format="%.3f", key="in_ttr_3")

if rel_nominal > 0:
    dif_h1 = round(((rel_nominal - h1_med) / rel_nominal) * 100, 4) if h1_med > 0 else 0.0
    dif_h2 = round(((rel_nominal - h2_med) / rel_nominal) * 100, 4) if h2_med > 0 else 0.0
    dif_h3 = round(((rel_nominal - h3_med) / rel_nominal) * 100, 4) if h3_med > 0 else 0.0
else:
    dif_h1, dif_h2, dif_h3 = 0.0, 0.0, 0.0

est_ttr_h1 = "Sin Medición" if h1_med == 0 else ("Revisar TAP" if abs(dif_h1) > 0.5 else "Aceptable")
est_ttr_h2 = "Sin Medición" if h2_med == 0 else ("Revisar TAP" if abs(dif_h2) > 0.5 else "Aceptable")
est_ttr_h3 = "Sin Medición" if h3_med == 0 else ("Revisar TAP" if abs(dif_h3) > 0.5 else "Aceptable")

st.info(
    f"• **{ttr_l1}** [{tap_seleccionado}]: Dif = **{dif_h1}%** → **{est_ttr_h1}**\n\n"
    f"• **{ttr_l2}** [{tap_seleccionado}]: Dif = **{dif_h2}%** → **{est_ttr_h2}**\n\n"
    f"• **{ttr_l3}** [{tap_seleccionado}]: Dif = **{dif_h3}%** → **{est_ttr_h3}**"
)

st.markdown("---")

# --- 2.2 Resistencia de los Enrollados ---
st.markdown(f"**Resistencia de los Enrollados (Microhmetro) - {grupo_conexion}**")

res_at_cols = st.columns(4)
unidad_at = res_at_cols[0].selectbox("Unidad AT", UNIDADES_OHM, index=1, key="in_u_res_at")
res_at_1 = res_at_cols[1].number_input(f"{label_at_1} ({unidad_at})", value=0.000, step=0.001, format="%.3f", key="in_res_at_1")
res_at_2 = res_at_cols[2].number_input(f"{label_at_2} ({unidad_at})", value=0.000, step=0.001, format="%.3f", key="in_res_at_2")
res_at_3 = res_at_cols[3].number_input(f"{label_at_3} ({unidad_at})", value=0.000, step=0.001, format="%.3f", key="in_res_at_3")

res_bt_cols = st.columns(4)
unidad_bt = res_bt_cols[0].selectbox("Unidad BT", UNIDADES_OHM, index=1, key="in_u_res_bt")
res_bt_1 = res_bt_cols[1].number_input(f"{label_bt_1} ({unidad_bt})", value=0.000, step=0.001, format="%.3f", key="in_res_bt_1")
res_bt_2 = res_bt_cols[2].number_input(f"{label_bt_2} ({unidad_bt})", value=0.000, step=0.001, format="%.3f", key="in_res_bt_2")
res_bt_3 = res_bt_cols[3].number_input(f"{label_bt_3} ({unidad_bt})", value=0.000, step=0.001, format="%.3f", key="in_res_bt_3")

st.markdown("---")

# --- 2.3 Aislación (Megohmetro - Test DAR con 4 decimales de entrada) ---
st.markdown("**Aislación (Megohmetro - Test DAR = Lectura 60s / Lectura 30s)**")

ais_cols = st.columns(4)
unidad_ais = ais_cols[0].selectbox("Unidad Aislamiento", UNIDADES_OHM, index=5, key="in_u_ais")

with ais_cols[1]:
    st.caption("AT - BT (5 kV)")
    dar_at_bt_30 = st.number_input(f"AT-BT 30s ({unidad_ais})", value=0.0000, step=0.0001, format="%.4f", key="in_dar_at_bt_30")
    dar_at_bt_60 = st.number_input(f"AT-BT 60s ({unidad_ais})", value=0.0000, step=0.0001, format="%.4f", key="in_dar_at_bt_60")
    dar_at_bt = round(dar_at_bt_60 / dar_at_bt_30, 2) if dar_at_bt_30 > 0 else 0.0
    cond_dar_at_bt, color_at_bt = evaluar_dar(dar_at_bt)
    st.metric("DAR AT-BT", f"{dar_at_bt:.2f}", delta=cond_dar_at_bt, delta_color=color_at_bt)

with ais_cols[2]:
    st.caption("AT - M (5 kV)")
    dar_at_m_30 = st.number_input(f"AT-M 30s ({unidad_ais})", value=0.0000, step=0.0001, format="%.4f", key="in_dar_at_m_30")
    dar_at_m_60 = st.number_input(f"AT-M 60s ({unidad_ais})", value=0.0000, step=0.0001, format="%.4f", key="in_dar_at_m_60")
    dar_at_m = round(dar_at_m_60 / dar_at_m_30, 2) if dar_at_m_30 > 0 else 0.0
    cond_dar_at_m, color_at_m = evaluar_dar(dar_at_m)
    st.metric("DAR AT-M", f"{dar_at_m:.2f}", delta=cond_dar_at_m, delta_color=color_at_m)

with ais_cols[3]:
    st.caption("BT - M (500 V)")
    dar_bt_m_30 = st.number_input(f"BT-M 30s ({unidad_ais})", value=0.0000, step=0.0001, format="%.4f", key="in_dar_bt_m_30")
    dar_bt_m_60 = st.number_input(f"BT-M 60s ({unidad_ais})", value=0.0000, step=0.0001, format="%.4f", key="in_dar_bt_m_60")
    dar_bt_m = round(dar_bt_m_60 / dar_bt_m_30, 2) if dar_bt_m_30 > 0 else 0.0
    cond_dar_bt_m, color_bt_m = evaluar_dar(dar_bt_m)
    st.metric("DAR BT-M", f"{dar_bt_m:.2f}", delta=cond_dar_bt_m, delta_color=color_bt_m)

st.markdown("---")

# ==============================================================================
# 3. INSPECCIÓN VISUAL
# ==============================================================================
st.subheader("3. Inspección Visual")
insp_col1, insp_col2 = st.columns(2)
with insp_col1:
    pintura = st.radio("Pintura", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_pintura")
    empaquetaduras = st.radio("Empaquetaduras", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_empaque")
    aisladores_at = st.radio("Aisladores AT", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_ais_at")
    aisladores_bt = st.radio("Aisladores BT", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_ais_bt")
    termometro = st.radio("Termómetro", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_termom")
    indicador_nivel = st.radio("Indicador de Nivel", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_ind_niv")

with insp_col2:
    valvula = st.radio("Válvula de Drenaje", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_valvula")
    prensas_at = st.radio("Prensas AT", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_prensas_at")
    prensas_bt = st.radio("Prensas BT", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_prensas_bt")
    copete_at = st.radio("Copete AT", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_copete_at")
    copete_bt = st.radio("Copete BT", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_copete_bt")
    flanges = st.radio("Flanges", ["Buen Estado", "Regular", "Malo"], horizontal=True, key="in_flanges")

st.markdown("---")

# ==============================================================================
# 4. CALIFICACIÓN Y DESTINO
# ==============================================================================
st.subheader("4. Calificación y Destino")
c_cal1, c_cal2, c_cal3 = st.columns(3)

with c_cal1:
    condicion_inspeccion = st.radio(
        "Condición según Inspección",
        ["Reutilizable (REUT)", "Mantención en Taller (MANT)", "Baja (MALO)"],
        key="in_cond_insp",
    )

with c_cal2:
    status_destino = st.selectbox(
        "Status de Usuario para Destino",
        [
            "Instalable (INST)",
            "Para reparación (REPA)",
            "Baja por falla (BFAL)",
            "Baja por obsolescencia (BOBS)",
            "Baja por robo (BROB)",
        ],
        key="in_status_destino",
    )

with c_cal3:
    tipo_mant_requerido = st.radio(
        "Tipo de Mantenimiento Requerido",
        ["Mant. correctivo mayor (MCM)", "Mant. preventivo básico (MPB)", "No aplica (NA)"],
        key="in_mant_req",
    )

st.markdown("---")

# ==============================================================================
# 5. OBSERVACIONES GENERALES (CATÁLOGO AMPLIADO)
# ==============================================================================
st.subheader("5. Observaciones Generales")
st.caption("Presione (+) junto a cada observación predefinida para agregarla al protocolo:")

for idx_opt, texto_opt in enumerate(OPCIONES_OBS_GENERALES):
    c_opt_txt, c_opt_btn = st.columns([6, 1])
    with c_opt_txt:
        st.write(f"• {texto_opt}")
    with c_opt_btn:
        if st.button("(+)", key=f"add_obs_{idx_opt}", help="Agregar observación"):
            if texto_opt not in st.session_state.lista_obs_generales:
                st.session_state.lista_obs_generales.append(texto_opt)
                st.rerun()

st.markdown("**Observaciones Generales seleccionadas para este protocolo:**")
if st.session_state.lista_obs_generales:
    for idx_sel, item_sel in enumerate(st.session_state.lista_obs_generales):
        c_sel_txt, c_sel_del = st.columns([6, 1])
        with c_sel_txt:
            st.success(f"{idx_sel + 1}. {item_sel}")
        with c_sel_del:
            if st.button("Quitar", key=f"del_obs_{idx_sel}", help="Quitar de la lista"):
                st.session_state.lista_obs_generales.pop(idx_sel)
                st.rerun()
else:
    st.info("Ninguna observación general agregada aún. Use los botones (+) de arriba.")

st.markdown("---")

# ==============================================================================
# 6. OBSERVACIONES ESPECÍFICAS Y CONCLUSIÓN AUTOMÁTICA
# ==============================================================================
st.subheader("6. Observaciones Específicas y Conclusión Automática")

observaciones_especificas = st.text_area(
    "Ingrese manualmente observaciones específicas encontradas en terreno (texto extenso):",
    placeholder="Escriba aquí hallazgos específicos, anomalías mecánicas/eléctricas o recomendaciones...",
    height=180,
    key="in_obs_esp",
)

# Cálculo permanente de la conclusión automática
conclusion_auto = generar_conclusion_automatica(
    dif_h1, dif_h2, dif_h3, dar_at_bt, dar_at_m, dar_bt_m, h1_med, h2_med, h3_med
)
st.info(conclusion_auto)

st.markdown("---")

# ==============================================================================
# GUARDAR REGISTRO EN CSV
# ==============================================================================
if st.button("Guardar Registro", type="primary", use_container_width=True):
    # Corrección de resistencia AT promedio a 75 °C (constante cobre = 235)
    prom_res_at = (res_at_1 + res_at_2 + res_at_3) / 3.0
    factor_temp = (235.0 + 75.0) / (235.0 + float(temp_ambiente))
    res_at_75 = round(prom_res_at * factor_temp, 4)

    lista_rutas_fotos = []
    if fotos_equipo:
        proto_clean = str(n_protocolo).strip() or "SN"
        for i, archivo_foto in enumerate(fotos_equipo[:15]):
            ext_f = os.path.splitext(archivo_foto.name)[1] or ".jpg"
            ruta_foto = os.path.join(CARPETA_FOTOS, f"protocolo_{proto_clean}_foto_{i + 1}{ext_f}")
            with open(ruta_foto, "wb") as f:
                f.write(archivo_foto.getbuffer())
            lista_rutas_fotos.append(ruta_foto)

    obs_generales_str = " | ".join(st.session_state.lista_obs_generales)
    comentarios_fotos_str = " | ".join([c.replace("|", "-") for c in comentarios_fotos])

    nuevo_registro = {
        "N° Protocolo": n_protocolo,
        "Fecha": str(fecha_inspeccion),
        "Cliente": cliente,
        "Marca": marca_equipo,
        "ID Equipo": id_equipo,
        "N° Serie": n_serie,
        "Potencia (kVA)": potencia_trafo,
        "Lugar Inspección": lugar_inspeccion,
        "Tipo Instalacion": tipo_instalacion,
        "Refrigeración": refrigeracion,
        "Tipo Líquido": tipo_liquido,
        "Temp. Líquido (°C)": temp_liquido,
        "Nivel Líquido": nivel_liquido,
        "Grupo Conexion": grupo_conexion,
        "TAP": tap_seleccionado,
        "Temp. Amb (°C)": temp_ambiente,
        "Humedad (%)": humedad,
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
        "Condición según Inspección": condicion_inspeccion,
        "Status de Usuario para Destino": status_destino,
        "Tipo de Mantenimiento Requerido": tipo_mant_requerido,
        "DIAGNOSTICO_AUTO": conclusion_auto,
        "Observaciones Generales": obs_generales_str,
        "Observaciones Especificas": observaciones_especificas,
        "Rutas Fotos": "|".join(lista_rutas_fotos),
        "Comentarios Fotos": comentarios_fotos_str,
    }

    df_nuevo = pd.DataFrame([nuevo_registro])
    if os.path.exists(ARCHIVO_CSV):
        df_prev = pd.read_csv(ARCHIVO_CSV)
        df_comb = pd.concat([df_prev, df_nuevo], ignore_index=True)
        df_comb.to_csv(ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig")
    else:
        df_nuevo.to_csv(ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig")

    st.success(f"Registro N° {n_protocolo} guardado exitosamente.")


# ==============================================================================
# GENERACIÓN DE PDF CORPORATIVO PROPORCIONAL Y DESCARGAS
# ==============================================================================
class PDFPaginado(FPDF):
    """Clase FPDF con pie de página numerado."""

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
    g_conectado = str(ultimo.get("Grupo Conexion", "Dyn1 (Tipo H-X)"))
    (pdf_at_1, pdf_at_2, pdf_at_3), (pdf_bt_1, pdf_bt_2, pdf_bt_3), (ttr_pdf1, ttr_pdf2, ttr_pdf3) = (
        obtener_etiquetas_conexion(g_conectado)
    )

    pdf = PDFPaginado(orientation="P", unit="mm", format="A4")
    FUENTE, USA_UNICODE = configurar_fuente_unicode(pdf)
    pdf.fuente_doc = FUENTE

    pdf.alias_nb_pages()
    pdf.set_margins(left=10, top=7.5, right=10)
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    COLOR_FONDO_AZUL = (220, 230, 242)
    COLOR_TEXTO_NAVY = (20, 52, 100)
    SALTO_SECCION = 3.5
    ALTO_TITULO = 5.0

    def txt(valor):
        return limpiar_texto(valor, USA_UNICODE)

    # --- ENCABEZADO ---
    y_header = pdf.get_y()
    if RUTA_LOGO:
        box_w, box_h = 36, 20
        pdf.rect(10, y_header, box_w, box_h)
        try:
            with Image.open(RUTA_LOGO) as im_logo:
                w_px, h_px = im_logo.size
            ratio = w_px / h_px if h_px > 0 else 1.0
            max_w, max_h = 32.0, 17.5
            logo_h = max_h if (max_w / max_h) > ratio else max_w / ratio
            logo_w = logo_h * ratio if (max_w / max_h) > ratio else max_w
        except Exception:
            logo_w, logo_h = 20.0, 17.5

        pdf.image(
            RUTA_LOGO,
            x=10 + (box_w - logo_w) / 2.0,
            y=y_header + (box_h - logo_h) / 2.0,
            w=logo_w,
            h=logo_h,
        )
        pdf.set_xy(10 + box_w, y_header)
        pdf.set_font(FUENTE, "B", 10.5)
        pdf.cell(
            190 - box_w,
            11,
            txt=txt(f"PROTOCOLO DE MEDICIÓN N°{ultimo.get('N° Protocolo', '')} - DIAGNÓSTICO DE TRANSFORMADOR"),
            border=1,
            ln=True,
            align="C",
        )
        pdf.set_x(10 + box_w)
        pdf.set_font(FUENTE, "", 8.2)
        pdf.cell(
            190 - box_w,
            9,
            txt="SVF INGENIERÍA ELÉCTRICA E INDUSTRIAL | RUT: 76.251.578-4",
            border=1,
            ln=True,
            align="C",
        )
    else:
        pdf.set_font(FUENTE, "B", 11.5)
        pdf.cell(
            190,
            10,
            txt=txt(f"PROTOCOLO DE MEDICIÓN N°{ultimo.get('N° Protocolo', '')} - SVF INGENIERÍA"),
            border=1,
            ln=True,
            align="C",
        )

    pdf.ln(SALTO_SECCION)

    # --- 1. IDENTIFICACIÓN ---
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.set_fill_color(*COLOR_FONDO_AZUL)
    pdf.cell(190, ALTO_TITULO, txt=" 1. IDENTIFICACIÓN / INFORMACIÓN GENERAL", border=1, ln=True, fill=True)
    pdf.set_font(FUENTE, "", 7.5)

    h_id = 4.2
    pdf.cell(35, h_id, "Cliente / Marca:", border=1)
    pdf.cell(155, h_id, txt(f"{ultimo.get('Cliente', '')} / {ultimo.get('Marca', '')}"), border=1, ln=True)

    pdf.cell(35, h_id, "ID / N° Serie:", border=1)
    pdf.cell(80, h_id, txt(f"{ultimo.get('ID Equipo', '')} (S/N: {ultimo.get('N° Serie', '')})"), border=1)
    pdf.cell(35, h_id, "Potencia (kVA):", border=1)
    pdf.cell(40, h_id, txt(ultimo.get("Potencia (kVA)", "")), border=1, ln=True)

    pdf.cell(35, h_id, "Grupo Conexión:", border=1)
    pdf.cell(60, h_id, txt(g_conectado), border=1)
    pdf.cell(35, h_id, "Enfriamiento:", border=1)
    pdf.cell(60, h_id, txt(ultimo.get("Refrigeración", "")), border=1, ln=True)

    pdf.cell(35, h_id, "Tipo Líquido:", border=1)
    pdf.cell(60, h_id, txt(ultimo.get("Tipo Líquido", "")), border=1)
    pdf.cell(35, h_id, "T. Líq. / Nivel:", border=1)
    pdf.cell(
        60,
        h_id,
        txt(f"{ultimo.get('Temp. Líquido (°C)', '')} °C / {ultimo.get('Nivel Líquido', '')}"),
        border=1,
        ln=True,
    )

    pdf.cell(35, h_id, "Fecha / Lugar:", border=1)
    pdf.cell(60, h_id, txt(f"{ultimo.get('Fecha', '')} - {ultimo.get('Lugar Inspección', '')}"), border=1)
    pdf.cell(35, h_id, "T. Amb. / Humedad:", border=1)
    pdf.cell(
        60,
        h_id,
        txt(f"{ultimo.get('Temp. Amb (°C)', '')} °C / {ultimo.get('Humedad (%)', '')}% | {ultimo.get('TAP', '')}"),
        border=1,
        ln=True,
    )
    pdf.ln(SALTO_SECCION)

    # --- 2. PRUEBAS ELÉCTRICAS ---
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.cell(190, ALTO_TITULO, txt=" 2. PRUEBAS ELÉCTRICAS", border=1, ln=True, fill=True)

    h_pr = 4.2
    pdf.set_font(FUENTE, "B", 7.4)
    pdf.cell(
        190,
        h_pr,
        txt=txt(f" Razón de Transformación (TTR - {ultimo.get('TAP', '')} - Dif % ≤ 0.5% - {g_conectado})"),
        border=1,
        ln=True,
    )
    pdf.set_font(FUENTE, "", 6.8)
    pdf.cell(20, h_pr, "Rel. Nom", border=1, align="C")
    pdf.cell(30, h_pr, f"{ttr_pdf1}", border=1, align="C")
    pdf.cell(28, h_pr, "%Dif / Est", border=1, align="C")
    pdf.cell(30, h_pr, f"{ttr_pdf2}", border=1, align="C")
    pdf.cell(28, h_pr, "%Dif / Est", border=1, align="C")
    pdf.cell(30, h_pr, f"{ttr_pdf3}", border=1, align="C")
    pdf.cell(24, h_pr, "%Dif / Est", border=1, align="C", ln=True)

    pdf.cell(20, h_pr, txt(ultimo.get("Rel Nominal", "")), border=1, align="C")
    pdf.cell(30, h_pr, txt(ultimo.get("TTR 1 Med", "")), border=1, align="C")
    pdf.cell(28, h_pr, txt(f"{ultimo.get('Dif % 1', '')}% ({ultimo.get('Est TTR 1', '')})"), border=1, align="C")
    pdf.cell(30, h_pr, txt(ultimo.get("TTR 2 Med", "")), border=1, align="C")
    pdf.cell(28, h_pr, txt(f"{ultimo.get('Dif % 2', '')}% ({ultimo.get('Est TTR 2', '')})"), border=1, align="C")
    pdf.cell(30, h_pr, txt(ultimo.get("TTR 3 Med", "")), border=1, align="C")
    pdf.cell(24, h_pr, txt(f"{ultimo.get('Dif % 3', '')}% ({ultimo.get('Est TTR 3', '')})"), border=1, align="C", ln=True)

    # Resistencias
    u_at = ultimo.get("Unidad AT", "mΩ")
    u_bt = ultimo.get("Unidad BT", "mΩ")
    pdf.set_font(FUENTE, "B", 7.4)
    pdf.cell(190, h_pr, txt=" Resistencia de los Enrollados (Microhmetro)", border=1, ln=True)
    pdf.set_font(FUENTE, "", 6.9)
    pdf.cell(48, h_pr, txt(f"{pdf_at_1}: {ultimo.get('Res AT 1', '')} {u_at}"), border=1)
    pdf.cell(47, h_pr, txt(f"{pdf_at_2}: {ultimo.get('Res AT 2', '')} {u_at}"), border=1)
    pdf.cell(48, h_pr, txt(f"{pdf_at_3}: {ultimo.get('Res AT 3', '')} {u_at}"), border=1)
    pdf.cell(47, h_pr, txt(f"Rm 75°C: {ultimo.get('Res AT 75C', '')} {u_at}"), border=1, ln=True)

    pdf.cell(63, h_pr, txt(f"{pdf_bt_1}: {ultimo.get('Res BT 1', '')} {u_bt}"), border=1)
    pdf.cell(63, h_pr, txt(f"{pdf_bt_2}: {ultimo.get('Res BT 2', '')} {u_bt}"), border=1)
    pdf.cell(64, h_pr, txt(f"{pdf_bt_3}: {ultimo.get('Res BT 3', '')} {u_bt}"), border=1, ln=True)

    # Aislación DAR
    u_ais = ultimo.get("Unidad Aislacion", "GΩ")
    pdf.set_font(FUENTE, "B", 7.4)
    pdf.cell(
        190,
        h_pr,
        txt=txt(f" Aislación (Megohmetro en {u_ais} - DAR <1 Deficiente | 1-1.4 Aceptable | >1.4 Excelente)"),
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
        pdf.cell(30, h_pr, txt(ultimo.get(pdar, "")), border=1, align="C")

        estado_txt = txt(ultimo.get(pest, ""))
        if estado_txt == "Deficiente":
            pdf.set_text_color(200, 0, 0)
        elif estado_txt in ("Aceptable", "Excelente"):
            pdf.set_text_color(0, 130, 0)
        else:
            pdf.set_text_color(90, 90, 90)
        pdf.set_font(FUENTE, "B", 6.9)
        pdf.cell(45, h_pr, estado_txt, border=1, align="C", ln=True)
        pdf.set_font(FUENTE, "", 6.9)
        pdf.set_text_color(0, 0, 0)
    pdf.ln(SALTO_SECCION)

    # --- 3. INSPECCIÓN VISUAL ---
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.cell(190, ALTO_TITULO, txt=" 3. INSPECCIÓN VISUAL", border=1, ln=True, fill=True)
    pdf.set_font(FUENTE, "", 7.2)

    insp_items = [
        ("Pintura", "Pintura", "Válvula de drenaje", "Válvula Drenaje"),
        ("Empaquetaduras", "Empaquetaduras", "Prensas AT", "Prensas AT"),
        ("Aisladores AT", "Aisladores AT", "Prensas BT", "Prensas BT"),
        ("Aisladores BT", "Aisladores BT", "Copete AT", "Copete AT"),
        ("Termómetro", "Termómetro", "Copete BT", "Copete BT"),
        ("Indicador de Nivel", "Indicador Nivel", "Flanges", "Flanges"),
    ]
    for l1, k1, l2, k2 in insp_items:
        pdf.cell(35, 4.0, txt(l1), border=1)
        pdf.cell(60, 4.0, txt(ultimo.get(k1, "")), border=1)
        pdf.cell(35, 4.0, txt(l2), border=1)
        pdf.cell(60, 4.0, txt(ultimo.get(k2, "")), border=1, ln=True)
    pdf.ln(SALTO_SECCION)

    # --- 4. OBSERVACIONES Y CONCLUSIÓN (PROPORCIONAL AL TEXTO) ---
    pdf.set_font(FUENTE, "B", 8.5)
    pdf.cell(
        190,
        ALTO_TITULO,
        txt=" 4. OBSERVACIONES GENERALES, ESPECÍFICAS Y CONCLUSIÓN DEL EQUIPO",
        border=1,
        ln=True,
        fill=True,
    )
    pdf.set_font(FUENTE, "", 7.2)

    obs_gen_raw = txt(ultimo.get("Observaciones Generales", "")).strip()
    obs_esp_raw = txt(ultimo.get("Observaciones Especificas", "")).strip()
    diag_auto_raw = txt(ultimo.get("DIAGNOSTICO_AUTO", "")).strip()

    obs_gen_fmt = (
        "\n".join([f"- {o.strip()}" for o in obs_gen_raw.split("|") if o.strip()])
        if obs_gen_raw
        else "Sin observaciones generales seleccionadas."
    )
    obs_esp_fmt = obs_esp_raw if obs_esp_raw else "Sin observaciones específicas."

    texto_obs = (
        f"OBSERVACIONES GENERALES:\n{obs_gen_fmt}\n\n"
        f"OBSERVACIONES ESPECÍFICAS:\n{obs_esp_fmt}\n\n"
        f"CONCLUSIÓN TÉCNICA:\n{diag_auto_raw}"
    )

    # Multi_cell con borde automático para escalar proporcionalmente y saltar página si es extenso
    pdf.multi_cell(190, 3.8, txt(texto_obs), border=1, align="L")
    pdf.ln(SALTO_SECCION)

    # --- 5. CALIFICACIÓN Y DESTINO ---
    pdf.set_font(FUENTE, "B", 7.4)
    pdf.cell(95, 4.4, "Calificación / Status de Destino:", border=1, fill=True)
    pdf.cell(95, 4.4, "Tipo de Mantenimiento Requerido:", border=1, fill=True, ln=True)

    pdf.set_font(FUENTE, "", 7.2)
    pdf.cell(
        95,
        4.4,
        txt(f"{ultimo.get('Condición según Inspección', '')} -> {ultimo.get('Status de Usuario para Destino', '')}"),
        border=1,
    )
    pdf.cell(95, 4.4, txt(ultimo.get("Tipo de Mantenimiento Requerido", "")), border=1, ln=True)

    # --- 6. BLOQUE DE FIRMAS ---
    if pdf.get_y() + 44 > 282:
        pdf.add_page()
    pdf.ln(4.0)

    y_firma = pdf.get_y()
    firma_sec_proc = procesar_firma(RUTA_FIRMA_SEC)
    firma_obra_proc = procesar_firma(RUTA_FIRMA_OBRA)

    if firma_sec_proc:
        pdf.image(firma_sec_proc, x=36, y=y_firma, w=34, h=15.0)
    if firma_obra_proc:
        pdf.image(firma_obra_proc, x=131, y=y_firma, w=38, h=15.0)

    pdf.ln(16.0)
    pdf.set_font(FUENTE, "B", 7.6)
    pdf.cell(95, 3.6, txt="Ingeniero Eléctrico Aut. SEC, clase A", align="C")
    pdf.cell(95, 3.6, txt="Ingeniero a Cargo de la Obra - SVF", align="C", ln=True)
    pdf.set_font(FUENTE, "", 7.2)
    pdf.cell(95, 3.6, txt="RUT: 10.865.479-1", align="C")
    pdf.cell(95, 3.6, txt="SVF INGENIERÍA ELECT. E INDUST.", align="C", ln=True)
    pdf.ln(2.0)

    pdf.set_font(FUENTE, "", 6.8)
    pdf.cell(95, 4.0, "ELABORADO POR: Sr. Santiago Vásquez Fuentealba", border=1)
    pdf.cell(30, 4.0, "DPTO.: ELECT/PREV.", border=1)
    pdf.cell(65, 4.0, txt(f"APLICABLE A: {str(ultimo.get('Cliente', ''))[:28]}"), border=1, ln=True)
    pdf.cell(95, 4.0, "REVISADO / APROBADO: SVF INGENIERÍA ELÉCTRICA", border=1)
    pdf.cell(30, 4.0, "REV.: 4", border=1)
    pdf.cell(65, 4.0, txt(f"FECHA: {ultimo.get('Fecha', '')}"), border=1, ln=True)

    pdf.set_fill_color(*COLOR_FONDO_AZUL)
    pdf.set_text_color(*COLOR_TEXTO_NAVY)
    pdf.set_font(FUENTE, "B", 7.6)
    pdf.cell(
        190,
        5.0,
        txt="Contacto: celular: +56994409694  |  email: svasquez@svfingenieria.cl  |  www.svfingenieria.cl",
        border=1,
        ln=True,
        align="C",
        fill=True,
    )
    pdf.set_text_color(0, 0, 0)

    # --- 7. ANEXO FOTOGRÁFICO ---
    rutas_fotos_str = str(ultimo.get("Rutas Fotos", ""))
    comentarios_fotos_raw = str(ultimo.get("Comentarios Fotos", ""))
    if rutas_fotos_str and rutas_fotos_str != "nan":
        fotos_validas = [r for r in rutas_fotos_str.split("|") if r and os.path.exists(r)]
        lista_coms = (
            comentarios_fotos_raw.split(" | ")
            if (comentarios_fotos_raw and comentarios_fotos_raw != "nan")
            else []
        )

        if fotos_validas:
            pdf.add_page()
            pdf.set_fill_color(*COLOR_FONDO_AZUL)
            pdf.set_font(FUENTE, "B", 10)
            pdf.cell(
                190,
                7,
                txt=txt(f"ANEXO FOTOGRÁFICO - PROTOCOLO N°{ultimo.get('N° Protocolo', '')}"),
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
                pdf.cell(90, 5, f"FOTO N°{idx + 1}", border=1, align="C", fill=True)

                pdf.image(ruta_f, x=x_actual + 5, y=y_fila_actual + 6.5, w=80, h=52)

                pdf.set_xy(x_actual + 1.5, y_fila_actual + 60)
                pdf.set_font(FUENTE, "", 7)
                pdf.multi_cell(87, 3.5, txt(f"Obs: {comentario_actual}")[:115], align="L")

    pdf_bytes = bytes(pdf.output())

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        st.download_button(
            label="Descargar PDF Oficial",
            data=pdf_bytes,
            file_name=f"Protocolo_{ultimo.get('N° Protocolo', 'SVF')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with col_btn2:
        st.download_button(
            label="Descargar Historial en Excel (.csv)",
            data=df_historial.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
            file_name="registros_svf.csv",
            mime="text/csv",
            use_container_width=True,
        )