import math
import os
from datetime import date
import io
from PIL import Image
from fpdf import FPDF
import pandas as pd
import streamlit as st

# Configuración inicial de la aplicación
st.set_page_config(
    page_title="Protocolo Transformadores - SVF", layout="wide"
)

st.title(
    "Protocolo de Medición y Diagnóstico"
)  # Título prominente
st.markdown("---")

ARCHIVO_CSV = "registros_transformadores.csv"
CARPETA_FOTOS = "fotos_equipo"

if not os.path.exists(CARPETA_FOTOS):
    os.makedirs(CARPETA_FOTOS)

# Inicializar estado de sesión para la lista dinámica de Observaciones Generales
if "lista_obs_generales" not in st.session_state:
    st.session_state.lista_obs_generales = []


def buscar_imagen(base_name):
    """Busca imágenes corporativas aceptando doble extensión (.png.jpeg) o extensiones estándar."""
    for ext in [".png.jpeg", ".png", ".jpg", ".jpeg"]:
        ruta = base_name + ext
        if os.path.exists(ruta):
            return ruta
    return None


def procesar_firma(ruta_img):
    """Procesa la imagen de firma para eliminar el fondo gris o blanco claro y volverlo transparente."""
    if not ruta_img or not os.path.exists(ruta_img):
        return None
    try:
        img = Image.open(ruta_img).convert("RGBA")
        datas = img.getdata()

        new_data = []
        for item in datas:
            # item es (R, G, B, A)
            r, g, b, a = item
            # Si el píxel es cercano al blanco (> 200 en R, G, B), lo hacemos transparente
            if r > 200 and g > 200 and b > 200:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)

        img.putdata(new_data)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
    except Exception:
        return ruta_img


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
    id_equipo = st.text_input(
        "ID / Ubicación del Equipo", placeholder="Ej: Transformador N°14"
    )
    n_serie = st.text_input("N° de Serie", placeholder="Ej: 27693")
with col3:
    fecha_inspeccion = st.date_input("Fecha de Inspección", value=date.today())
    temp_ambiente = st.number_input(
        "Temp. Ambiente (°C)", value=20.0, step=0.1, format="%.1f"
    )
with col4:
    humedad = st.number_input("Humedad (%)", value=50.0, step=0.1, format="%.1f")
    temp_liquido = st.number_input(
        "Temp. Líquido (°C)", value=30.0, step=0.1, format="%.1f"
    )

c_lug1, c_lug2 = st.columns(2)
with c_lug1:
    lugar_inspeccion = st.selectbox(
        "Lugar de Inspección", ["Terreno", "Taller", "Almacen", "Contratista"]
    )
with c_lug2:
    nivel_liquido = st.text_input("Nivel de Líquido", placeholder="Ej: Normal")

st.markdown("---")

# ==========================================
# REGISTRO FOTOGRÁFICO ENUMERADO CON COMENTARIOS
# ==========================================
st.subheader("Registro Fotográfico del Equipo (Máx. 10 fotos)")
fotos_equipo = st.file_uploader(
    "Seleccione hasta 10 fotografías del equipo:",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
)

comentarios_fotos = []
if fotos_equipo:
    st.markdown("**Comentarios por fotografía adjunta:**")
    for idx_f, foto_up in enumerate(fotos_equipo[:10]):
        c_img, c_com = st.columns([1, 3])
        with c_img:
            st.image(foto_up, caption=f"Foto N°{idx_f + 1}", width=130)
        with c_com:
            com_f = st.text_input(
                f"Comentario Foto N°{idx_f + 1}",
                key=f"com_foto_{idx_f}",
                placeholder=f"Ingrese descripción o hallazgo de la Foto N°{idx_f + 1}...",
            )
            comentarios_fotos.append(com_f)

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

# Selector de TAP asociado en TTR
tap_seleccionado = st.selectbox(
    "Seleccionar TAP Asociado", ["TAP 1", "TAP 2", "TAP 3", "TAP 4", "TAP 5"]
)

# Razón de Transformación (TTR)
st.markdown("**Razón de Transformación (TTR) - Tolerancia: Dif % ≤ 0.5%**")
ttr_cols = st.columns(3)
v1_input = ttr_cols[0].number_input(
    "Tensión Primaria V1 (V)", value=13200.0, step=10.0, format="%.0f"
)
v2_input = ttr_cols[1].number_input(
    "Tensión Secundaria V2 (V)", value=400.0, step=1.0, format="%.0f"
)

# Cálculo de relación nominal (transformador Dyn: V1 * sqrt(3) / V2)
rel_nominal = (
    round((v1_input * math.sqrt(3)) / v2_input, 3) if v2_input > 0 else 0.0
)
ttr_cols[2].metric("Relación Nominal Calculada", f"{rel_nominal:.3f}")

ttr_med_cols = st.columns(3)
h1_h3 = ttr_med_cols[0].number_input(
    "H1-H3 Medido", value=0.000, step=0.001, format="%.3f"
)
h2_h1 = ttr_med_cols[1].number_input(
    "H2-H1 Medido", value=0.000, step=0.001, format="%.3f"
)
h3_h2 = ttr_med_cols[2].number_input(
    "H3-H2 Medido", value=0.000, step=0.001, format="%.3f"
)

if rel_nominal > 0:
    dif_h1_h3 = round(((rel_nominal - h1_h3) / rel_nominal) * 100, 4)
    dif_h2_h1 = round(((rel_nominal - h2_h1) / rel_nominal) * 100, 4)
    dif_h3_h2 = round(((rel_nominal - h3_h2) / rel_nominal) * 100, 4)
else:
    dif_h1_h3, dif_h2_h1, dif_h3_h2 = 0.0, 0.0, 0.0

# Condicionante TTR: |Dif %| > 0.5 -> "Revisar TAP", de lo contrario -> "Aceptable"
est_ttr_h1_h3 = "Revisar TAP" if abs(dif_h1_h3) > 0.5 else "Aceptable"
est_ttr_h2_h1 = "Revisar TAP" if abs(dif_h2_h1) > 0.5 else "Aceptable"
est_ttr_h3_h2 = "Revisar TAP" if abs(dif_h3_h2) > 0.5 else "Aceptable"

st.write(
    "**Fórmula de Diferencia %:** ((Rel. Nominal - Medido) / Rel. Nominal) * 100"
)
st.info(
    f"• H1-H3: (({rel_nominal} - {h1_h3}) / {rel_nominal}) * 100 = **{dif_h1_h3}%** → **{est_ttr_h1_h3}**\n"
    f"• H2-H1: (({rel_nominal} - {h2_h1}) / {rel_nominal}) * 100 = **{dif_h2_h1}%** → **{est_ttr_h2_h1}**\n"
    f"• H3-H2: (({rel_nominal} - {h3_h2}) / {rel_nominal}) * 100 = **{dif_h3_h2}%** → **{est_ttr_h3_h2}**"
)

st.markdown("---")

# Resistencia de los Enrollados con selector de unidad
st.markdown("**Resistencia de los Enrollados (Microhmetro)**")
unidades_medida = ["Ohm", "mOhm", "uOhm"]

res_at_cols = st.columns(4)
unidad_at = res_at_cols[0].selectbox("Unidad AT", unidades_medida, index=1)
res_h1_h3 = res_at_cols[1].number_input(
    f"AT H1-H3 ({unidad_at})", value=0.000, step=0.001, format="%.3f"
)
res_h2_h1 = res_at_cols[2].number_input(
    f"AT H2-H1 ({unidad_at})", value=0.000, step=0.001, format="%.3f"
)
res_h3_h2 = res_at_cols[3].number_input(
    f"AT H3-H2 ({unidad_at})", value=0.000, step=0.001, format="%.3f"
)

res_bt_cols = st.columns(4)
unidad_bt = res_bt_cols[0].selectbox("Unidad BT", unidades_medida, index=1)
res_x1_x0 = res_bt_cols[1].number_input(
    f"BT X1-X0 ({unidad_bt})", value=0.000, step=0.001, format="%.3f"
)
res_x2_x0 = res_bt_cols[2].number_input(
    f"BT X2-X0 ({unidad_bt})", value=0.000, step=0.001, format="%.3f"
)
res_x3_x0 = res_bt_cols[3].number_input(
    f"BT X3-X0 ({unidad_bt})", value=0.000, step=0.001, format="%.3f"
)

st.markdown("---")

# Aislación (Megohmetro - Test DAR en tiempo real)
st.markdown(
    "**Aislación (Megohmetro - Test DAR = Lectura 60s / Lectura 30s)**"
)


def evaluar_dar(valor_dar):
    """Clasifica el índice DAR según umbral técnico: <1 Deficiente (rojo), 1-1.4 Aceptable (verde), >1.4 Excelente (verde)."""
    if valor_dar < 1.0:
        return "Deficiente", "inverse"
    elif valor_dar <= 1.4:
        return "Aceptable", "normal"
    else:
        return "Excelente", "normal"


ais_cols = st.columns(3)

with ais_cols[0]:
    st.caption("AT - BT (5 kV)")
    dar_at_bt_30 = st.number_input(
        "AT-BT Inicial 30s (GOhm)", value=0.00, step=0.01, format="%.2f"
    )
    dar_at_bt_60 = st.number_input(
        "AT-BT Final 60s (GOhm)", value=0.00, step=0.01, format="%.2f"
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

with ais_cols[1]:
    st.caption("AT - M (5 kV)")
    dar_at_m_30 = st.number_input(
        "AT-M Inicial 30s (GOhm)", value=0.00, step=0.01, format="%.2f"
    )
    dar_at_m_60 = st.number_input(
        "AT-M Final 60s (GOhm)", value=0.00, step=0.01, format="%.2f"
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

with ais_cols[2]:
    st.caption("BT - M (500 V)")
    dar_bt_m_30 = st.number_input(
        "BT-M Inicial 30s (GOhm)", value=0.00, step=0.01, format="%.2f"
    )
    dar_bt_m_60 = st.number_input(
        "BT-M Final 60s (GOhm)", value=0.00, step=0.01, format="%.2f"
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
        "Pintura", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    empaquetaduras = st.radio(
        "Empaquetaduras", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    aisladores_at = st.radio(
        "Aisladores AT", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    aisladores_bt = st.radio(
        "Aisladores BT", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    termometro = st.radio(
        "Termómetro", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    indicador_nivel = st.radio(
        "Indicador de Nivel", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )

with insp_col2:
    valvula = st.radio(
        "Válvula de Drenaje", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    prensas_at = st.radio(
        "Prensas AT", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    prensas_bt = st.radio(
        "Prensas BT", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    copete_at = st.radio(
        "Copete AT", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    copete_bt = st.radio(
        "Copete BT", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )
    flanges = st.radio(
        "Flanges", ["Buen Estado", "Regular", "Malo"], horizontal=True
    )

st.markdown("---")

# ==========================================
# 4. CALIFICACIÓN Y DESTINO
# ==========================================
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

# ==========================================
# 5. OBSERVACIONES GENERALES (Lista dinámica con botón +)
# ==========================================
st.subheader("5. Observaciones Generales")
st.caption(
    "Presione (+) junto a cada observación predefinida para agregarla a la lista del protocolo:"
)

OPCIONES_OBS_GENERALES = [
    "Se desgasifica el equipo",
    "Se toman muestra de aceite para analisis de laboratorio FQ y CR.",
    "Se realiza limpieza general del equipo",
    "Se realiza limpieza general de bushing MT y BT",
    'Condicion del equipo (DAR>1) es "Excelente" o "Aceptable"',
    "Se observa corrosion en base del equipo",
    "Se deben reemplazar empaquetaduras de gorro BT",
    "Transformador en buen estado, puede seguir funcionando",
]

for idx_opt, texto_opt in enumerate(OPCIONES_OBS_GENERALES):
    c_opt_txt, c_opt_btn = st.columns([6, 1])
    with c_opt_txt:
        st.write(f"• {texto_opt}")
    with c_opt_btn:
        if st.button("(+)", key=f"add_obs_{idx_opt}", help="Agregar a la lista"):
            if texto_opt not in st.session_state.lista_obs_generales:
                st.session_state.lista_obs_generales.append(texto_opt)

st.markdown("**Observaciones Generales seleccionadas para este protocolo:**")
if st.session_state.lista_obs_generales:
    for idx_sel, item_sel in enumerate(st.session_state.lista_obs_generales):
        c_sel_txt, c_sel_del = st.columns([6, 1])
        with c_sel_txt:
            st.success(f"{idx_sel + 1}. {item_sel}")
        with c_sel_del:
            if st.button("Quitar", key=f"del_obs_{idx_sel}"):
                st.session_state.lista_obs_generales.pop(idx_sel)
                st.rerun()
else:
    st.info(
        "Ninguna observación general agregada aún. Use los botones (+) de arriba."
    )

st.markdown("---")

# ==========================================
# 6. OBSERVACIONES ESPECÍFICAS (Ingreso manual / teclado móvil)
# ==========================================
st.subheader("6. Observaciones Específicas")
observaciones_especificas = st.text_area(
    "Ingrese manualmente observaciones específicas encontradas en terreno:",
    placeholder="Toque aquí para escribir hallazgos específicos con el teclado...",
    height=130,
)

st.markdown("---")

# ==========================================
# BOTÓN GUARDAR REGISTRO
# ==========================================
if st.button("Guardar Registro", type="primary", use_container_width=True):
    # Cálculo de resistencia promedio en AT corregida a 75 °C (cobre: constante 235)
    prom_res_at = (res_h1_h3 + res_h2_h1 + res_h3_h2) / 3.0
    factor_temp = 235.0 + 75.0 / (235.0 + temp_ambiente)
    res_at_75 = round(prom_res_at * factor_temp, 4)

    lista_rutas_fotos = []
    if fotos_equipo:
        for i, archivo_foto in enumerate(fotos_equipo[:10]):
            ext_f = os.path.splitext(archivo_foto.name)[1] or ".jpg"
            ruta_foto = os.path.join(
                CARPETA_FOTOS, f"protocolo_{n_protocolo}_foto_{i+1}{ext_f}"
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
        "Temp. Amb (°C)": temp_ambiente,
        "Humedad (%)": humedad,
        "Temp. Líquido (°C)": temp_liquido,
        "Lugar Inspección": lugar_inspeccion,
        "Nivel Líquido": nivel_liquido,
        "TAP Asociado": tap_seleccionado,
        "V1 (V)": v1_input,
        "V2 (V)": v2_input,
        "Rel Nominal": rel_nominal,
        "TTR H1-H3": h1_h3,
        "TTR H2-H1": h2_h1,
        "TTR H3-H2": h3_h2,
        "Dif % H1-H3": dif_h1_h3,
        "Dif % H2-H1": dif_h2_h1,
        "Dif % H3-H2": dif_h3_h2,
        "Est TTR H1-H3": est_ttr_h1_h3,
        "Est TTR H2-H1": est_ttr_h2_h1,
        "Est TTR H3-H2": est_ttr_h3_h2,
        "Unidad AT": unidad_at,
        "Res AT H1-H3": res_h1_h3,
        "Res AT H2-H1": res_h2_h1,
        "Res AT H3-H2": res_h3_h2,
        "Res AT 75C": res_at_75,
        "Unidad BT": unidad_bt,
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
                ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig"
            )
    else:
        df_nuevo.to_csv(
            ARCHIVO_CSV, mode="w", header=True, index=False, encoding="utf-8-sig"
        )

    st.success(f"Registro N° {n_protocolo} guardado correctamente.")


def limpiar_texto(texto):
    """Normaliza cadenas para compatibilidad Latin-1 en FPDF."""
    if pd.isna(texto):
        return ""
    return str(texto).encode("latin-1", "replace").decode("latin-1")


class PDFPaginado(FPDF):
    """Clase personalizada para añadir paginación 'Página X de Y'."""

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "", 8)
        self.cell(
            0,
            10,
            f"Página {self.page_no()} de {{nb}}",
            align="C",
            ln=True,
        )


if os.path.exists(ARCHIVO_CSV):
    st.markdown("---")
    st.subheader("Historial y Descarga de Entregables")
    df_historial = pd.read_csv(ARCHIVO_CSV)
    st.dataframe(df_historial, use_container_width=True)

    ultimo = df_historial.iloc[-1]

    # ==========================================================
    # GENERACIÓN DEL PDF OFICIAL (PÁGINA 1: PROTOCOLO COMPLETO)
    # ==========================================================
    pdf = PDFPaginado(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()  # Habilita el contador total de páginas {nb}
    pdf.set_margins(left=10, top=7, right=10)
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()

    COLOR_FONDO_AZUL = (220, 230, 242)
    COLOR_TEXTO_NAVY = (20, 52, 100)

    # ENCABEZADO OFICIAL CON LOGO CIRCULAR AMPLIADO
    y_header = pdf.get_y()
    if RUTA_LOGO:
        # Logo ampliado para mayor presencia
        pdf.rect(10, y_header, 28, 18)
        pdf.image(RUTA_LOGO, x=14, y=y_header + 2, w=20, h=14)

        pdf.set_xy(38, y_header)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(
            162,
            9,
            txt=limpiar_texto(
                f"PROTOCOLO DE MEDICION N°{ultimo.get('N° Protocolo', '')} - DIAGNOSTICO DE TRANSFORMADOR"
            ),
            border=1,
            ln=True,
            align="C",
        )
        pdf.set_x(38)
        pdf.set_font("Arial", "", 8)
        pdf.cell(
            162,
            9,
            txt="SVF INGENIERIA ELECTRICA E INDUSTRIAL | RUT: 76.251.578-4",
            border=1,
            ln=True,
            align="C",
        )
    else:
        pdf.set_font("Arial", "B", 13)
        pdf.cell(
            190,
            9,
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
            6,
            txt="SVF INGENIERIA ELECTRICA E INDUSTRIAL | RUT: 76.251.578-4",
            border=1,
            ln=True,
            align="C",
        )

    pdf.ln(3)

    # 1. IDENTIFICACIÓN
    pdf.set_font("Arial", "B", 8.5)
    pdf.set_fill_color(*COLOR_FONDO_AZUL)
    pdf.cell(
        190,
        5,
        txt=" 1. IDENTIFICACION / INFORMACION GENERAL",
        border=1,
        ln=True,
        fill=True,
    )
    pdf.set_font("Arial", "", 8)

    pdf.cell(40, 4.3, "Nombre de Cliente:", border=1)
    pdf.cell(150, 4.3, limpiar_texto(ultimo.get("Cliente", "")), border=1, ln=True)

    pdf.cell(40, 4.3, "ID / Ubicación Equipo:", border=1)
    pdf.cell(75, 4.3, limpiar_texto(ultimo.get("ID Equipo", "")), border=1)
    pdf.cell(35, 4.3, "N° de Serie:", border=1)
    pdf.cell(40, 4.3, limpiar_texto(ultimo.get("N° Serie", "")), border=1, ln=True)

    pdf.cell(40, 4.3, "Fecha Inspección:", border=1)
    pdf.cell(35, 4.3, limpiar_texto(ultimo.get("Fecha", "")), border=1)
    pdf.cell(30, 4.3, "T. Amb. (°C):", border=1)
    pdf.cell(25, 4.3, f"{ultimo.get('Temp. Amb (°C)', '')} °C", border=1)
    pdf.cell(30, 4.3, "Humedad (%):", border=1)
    pdf.cell(30, 4.3, f"{ultimo.get('Humedad (%)', '')} %", border=1, ln=True)

    pdf.cell(40, 4.3, "Lugar de Inspección:", border=1)
    pdf.cell(35, 4.3, limpiar_texto(ultimo.get("Lugar Inspección", "")), border=1)
    pdf.cell(30, 4.3, "T. Líquido (°C):", border=1)
    pdf.cell(25, 4.3, f"{ultimo.get('Temp. Líquido (°C)', '')} °C", border=1)
    pdf.cell(30, 4.3, "Nivel Líquido:", border=1)
    pdf.cell(
        30, 4.3, limpiar_texto(ultimo.get("Nivel Líquido", "")), border=1, ln=True
    )
    pdf.ln(1.8)

    # 2. PRUEBAS ELÉCTRICAS
    pdf.set_font("Arial", "B", 8.5)
    pdf.cell(190, 5, txt=" 2. PRUEBAS ELECTRICAS", border=1, ln=True, fill=True)

    # TAP Asociado
    pdf.set_font("Arial", "B", 7.5)
    pdf.cell(40, 4.3, "TAP Asociado:", border=1)
    pdf.set_font("Arial", "", 7.5)
    pdf.cell(150, 4.3, limpiar_texto(ultimo.get("TAP Asociado", "TAP 1")), border=1, ln=True)

    # TTR con Diagnóstico (≤ 0.5% Aceptable / > 0.5% Revisar TAP)
    pdf.set_font("Arial", "B", 7.5)
    pdf.cell(
        190,
        4.3,
        txt=" Razon de Transformacion (TTR - Tolerancia ≤ 0.5%)",
        border=1,
        ln=True,
    )
    pdf.set_font("Arial", "", 7)
    pdf.cell(22, 4.3, "Rel. Nominal", border=1, align="C")
    pdf.cell(28, 4.3, "H1-H3 Med.", border=1, align="C")
    pdf.cell(28, 4.3, "%Dif / Estado", border=1, align="C")
    pdf.cell(28, 4.3, "H2-H1 Med.", border=1, align="C")
    pdf.cell(28, 4.3, "%Dif / Estado", border=1, align="C")
    pdf.cell(28, 4.3, "H3-H2 Med.", border=1, align="C")
    pdf.cell(28, 4.3, "%Dif / Estado", border=1, align="C", ln=True)

    pdf.cell(22, 4.3, str(ultimo.get("Rel Nominal", "")), border=1, align="C")
    pdf.cell(28, 4.3, str(ultimo.get("TTR H1-H3", "")), border=1, align="C")
    pdf.cell(
        28,
        4.3,
        f"{ultimo.get('Dif % H1-H3', '')}% ({limpiar_texto(ultimo.get('Est TTR H1-H3', ''))})",
        border=1,
        align="C",
    )
    pdf.cell(28, 4.3, str(ultimo.get("TTR H2-H1", "")), border=1, align="C")
    pdf.cell(
        28,
        4.3,
        f"{ultimo.get('Dif % H2-H1', '')}% ({limpiar_texto(ultimo.get('Est TTR H2-H1', ''))})",
        border=1,
        align="C",
    )
    pdf.cell(28, 4.3, str(ultimo.get("TTR H3-H2", "")), border=1, align="C")
    pdf.cell(
        28,
        4.3,
        f"{ultimo.get('Dif % H3-H2', '')}% ({limpiar_texto(ultimo.get('Est TTR H3-H2', ''))})",
        border=1,
        align="C",
        ln=True,
    )
    pdf.ln(1.5)

    # Resistencias con unidad seleccionada
    pdf.set_font("Arial", "B", 7.5)
    pdf.cell(
        190,
        4.3,
        txt=" Resistencia de los Enrollados (Microhmetro)",
        border=1,
        ln=True,
    )
    pdf.set_font("Arial", "", 7.5)
    u_at = ultimo.get("Unidad AT", "mOhm")
    pdf.cell(
        47,
        4.3,
        f"AT H1-H3: {ultimo.get('Res AT H1-H3', '')} {u_at}",
        border=1,
    )
    pdf.cell(
        47,
        4.3,
        f"AT H2-H1: {ultimo.get('Res AT H2-H1', '')} {u_at}",
        border=1,
    )
    pdf.cell(
        48,
        4.3,
        f"AT H3-H2: {ultimo.get('Res AT H3-H2', '')} {u_at}",
        border=1,
    )
    pdf.cell(
        48, 4.3, f"Rm a 75°C: {ultimo.get('Res AT 75C', '')} Ohm", border=1, ln=True
    )

    u_bt = ultimo.get("Unidad BT", "mOhm")
    pdf.cell(
        63,
        4.3,
        f"BT X1-X0: {ultimo.get('Res BT X1-X0', '')} {u_bt}",
        border=1,
    )
    pdf.cell(
        63,
        4.3,
        f"BT X2-X0: {ultimo.get('Res BT X2-X0', '')} {u_bt}",
        border=1,
    )
    pdf.cell(
        64,
        4.3,
        f"BT X3-X0: {ultimo.get('Res BT X3-X0', '')} {u_bt}",
        border=1,
        ln=True,
    )
    pdf.ln(1.5)

    # Aislación DAR
    pdf.set_font("Arial", "B", 7.5)
    pdf.cell(
        190,
        4.3,
        txt=" Aislacion (Megohmetro - DAR <1 Deficiente | 1-1.4 Aceptable | >1.4 Excelente)",
        border=1,
        ln=True,
    )
    pdf.set_font("Arial", "", 7.5)
    pdf.cell(45, 4.3, "Circuito", border=1)
    pdf.cell(35, 4.3, "Inicial (30 s)", border=1, align="C")
    pdf.cell(35, 4.3, "Final (60 s)", border=1, align="C")
    pdf.cell(30, 4.3, "Indice DAR", border=1, align="C")
    pdf.cell(45, 4.3, "Condicion Aislamiento", border=1, align="C", ln=True)

    for circuito, p30, p60, pdar, pest in [
        ("AT - BT (5 kV)", "AT-BT 30s", "AT-BT 60s", "DAR AT-BT", "Estado DAR AT-BT"),
        ("AT - M (5 kV)", "AT-M 30s", "AT-M 60s", "DAR AT-M", "Estado DAR AT-M"),
        ("BT - M (500 V)", "BT-M 30s", "BT-M 60s", "DAR BT-M", "Estado DAR BT-M"),
    ]:
        pdf.set_text_color(0, 0, 0)
        pdf.cell(45, 4.3, circuito, border=1)
        pdf.cell(35, 4.3, f"{ultimo.get(p30, '')} GOhm", border=1, align="C")
        pdf.cell(35, 4.3, f"{ultimo.get(p60, '')} GOhm", border=1, align="C")
        pdf.cell(30, 4.3, str(ultimo.get(pdar, "")), border=1, align="C")

        estado_txt = limpiar_texto(ultimo.get(pest, ""))
        if estado_txt == "Deficiente":
            pdf.set_text_color(200, 0, 0)
        else:
            pdf.set_text_color(0, 130, 0)
        pdf.set_font("Arial", "B", 7.5)
        pdf.cell(45, 4.3, estado_txt, border=1, align="C", ln=True)
        pdf.set_font("Arial", "", 7.5)
        pdf.set_text_color(0, 0, 0)
    pdf.ln(1.8)

    # 3. INSPECCIÓN VISUAL
    pdf.set_font("Arial", "B", 8.5)
    pdf.cell(190, 5, txt=" 3. INSPECCION VISUAL", border=1, ln=True, fill=True)
    pdf.set_font("Arial", "", 7.5)

    insp_items = [
        ("Pintura", "Pintura", "Valvula de drenaje", "Válvula Drenaje"),
        ("Empaquetaduras", "Empaquetaduras", "Prensas AT", "Prensas AT"),
        ("Aisladores AT", "Aisladores AT", "Prensas BT", "Prensas BT"),
        ("Aisladores BT", "Aisladores BT", "Copete AT", "Copete AT"),
        ("Termometro", "Termómetro", "Copete BT", "Copete BT"),
        ("Indicador de Nivel", "Indicador Nivel", "Flanges", "Flanges"),
    ]
    for l1, k1, l2, k2 in insp_items:
        pdf.cell(35, 4.3, l1, border=1)
        pdf.cell(60, 4.3, limpiar_texto(ultimo.get(k1, "")), border=1)
        pdf.cell(35, 4.3, l2, border=1)
        pdf.cell(60, 4.3, limpiar_texto(ultimo.get(k2, "")), border=1, ln=True)
    pdf.ln(1.8)

    # 4. OBSERVACIONES GENERALES (Lista con hasta 5 vertical, resto continuo proporcional)
    pdf.set_font("Arial", "B", 8.5)
    pdf.cell(190, 5, txt=" 4. OBSERVACIONES GENERALES", border=1, ln=True, fill=True)
    pdf.set_font("Arial", "", 7.5)
    obs_gen_raw = str(ultimo.get("Observaciones Generales", ""))

    if obs_gen_raw and obs_gen_raw != "nan" and obs_gen_raw.strip():
        items_obs = [o.strip() for o in obs_gen_raw.split("|") if o.strip()]

        if len(items_obs) <= 5:
            # Si son ≤ 5, formato de lista vertical estándar
            texto_obs_gen = "\n".join([f"- {it}" for it in items_obs])
            pdf.multi_cell(190, 3.6, limpiar_texto(texto_obs_gen), border=1)
        else:
            # Los primeros 5 en columna izquierda (mitad ancho), los restantes derecha
            primera_mitad = items_obs[:5]
            segunda_mitad = items_obs[5:]

            col_izq = "\n".join([f"- {it}" for it in primera_mitad])
            col_der = "\n".join([f"- {it}" for it in segunda_mitad])

            y_antes_tabla = pdf.get_y()
            pdf.multi_cell(95, 3.6, limpiar_texto(col_izq), border=1)
            pdf.set_xy(105, y_antes_tabla)
            pdf.multi_cell(95, 3.6, limpiar_texto(col_der), border=1)
    else:
        texto_obs_gen = "Sin observaciones generales seleccionadas."
        pdf.multi_cell(190, 3.6, limpiar_texto(texto_obs_gen), border=1)

    pdf.ln(1.5)

    # 5. OBSERVACIONES ESPECÍFICAS
    pdf.set_font("Arial", "B", 8.5)
    pdf.cell(190, 5, txt=" 5. OBSERVACIONES ESPECIFICAS", border=1, ln=True, fill=True)
    pdf.set_font("Arial", "", 7.5)
    obs_esp_raw = str(ultimo.get("Observaciones Especificas", ""))
    if not obs_esp_raw or obs_esp_raw == "nan" or not obs_esp_raw.strip():
        obs_esp_raw = "Sin observaciones especificas."
    pdf.multi_cell(190, 3.6, limpiar_texto(obs_esp_raw), border=1)
    pdf.ln(1.8)

    # 6. CALIFICACIÓN Y DESTINO
    pdf.set_font("Arial", "B", 7.5)
    pdf.cell(63, 4.5, "Calificacion definitiva:", border=1, fill=True)
    pdf.cell(63, 4.5, "Status de usuario para destino:", border=1, fill=True)
    pdf.cell(64, 4.5, "Tipo de Mantenimiento requerido:", border=1, fill=True, ln=True)

    pdf.set_font("Arial", "", 7.5)
    pdf.cell(
        63, 4.3, f"Reutilizable (REUT): [{ultimo.get('REUT', ' ')}]", border=1
    )
    pdf.cell(
        63, 4.3, f"Baja por falla (BFAL): [{ultimo.get('BFAL', ' ')}]", border=1
    )
    pdf.cell(
        64,
        4.3,
        f"Mant. correctivo mayor (MCM): [{ultimo.get('MCM', ' ')}]",
        border=1,
        ln=True,
    )

    pdf.cell(
        63,
        4.3,
        f"Mantencion Taller (MANT): [{ultimo.get('MANT', ' ')}]",
        border=1,
    )
    pdf.cell(
        63,
        4.3,
        f"Baja obsolescencia (BOBS): [{ultimo.get('BOBS', ' ')}]",
        border=1,
    )
    pdf.cell(
        64,
        4.3,
        f"Mant. preventivo basico (MPB): [{ultimo.get('MPB', ' ')}]",
        border=1,
        ln=True,
    )

    pdf.cell(63, 4.3, f"Baja (MALO): [{ultimo.get('MALO', ' ')}]", border=1)
    pdf.cell(
        63, 4.3, f"Baja por robo (BROB): [{ultimo.get('BROB', ' ')}]", border=1
    )
    pdf.cell(
        64, 4.3, f"No aplica (NA): [{ultimo.get('NA', ' ')}]", border=1, ln=True
    )

    pdf.cell(63, 4.3, "", border=1)
    pdf.cell(
        63,
        4.3,
        f"Para reparacion (REPA): [{ultimo.get('REPA', ' ')}]",
        border=1,
    )
    pdf.cell(
        64, 4.3, f"Instalable (INST): [{ultimo.get('INST', ' ')}]", border=1, ln=True
    )

    # 7. BLOQUE DE FIRMAS FIJAS, PIE DOCUMENTAL Y CONTACTO (ANCLADO AL FINAL DE PÁGINA 1)
    if pdf.get_y() < 246:
        pdf.set_y(246)
    else:
        pdf.ln(2)

    y_firma = pdf.get_y()

    # Procesar y estampar firmas sin fondo gris
    firma_sec_procesada = procesar_firma(RUTA_FIRMA_SEC)
    firma_obra_procesada = procesar_firma(RUTA_FIRMA_OBRA)

    if firma_sec_procesada:
        pdf.image(firma_sec_procesada, x=36, y=y_firma, w=34, h=16)

    if firma_obra_procesada:
        pdf.image(firma_obra_procesada, x=131, y=y_firma, w=38, h=16)

    pdf.ln(17)
    pdf.set_font("Arial", "B", 8)
    pdf.cell(95, 3.8, txt="Ingeniero Electrico Aut. SEC, clase A", align="C")
    pdf.cell(
        95, 3.8, txt="Ingeniero a Cargo de la Obra - SVF", align="C", ln=True
    )
    pdf.set_font("Arial", "", 7.5)
    pdf.cell(95, 3.8, txt="RUT: 10.865.479-1", align="C")
    pdf.cell(
        95, 3.8, txt="SVF INGENIERIA ELECT. E INDUST.", align="C", ln=True
    )
    pdf.ln(2)

    pdf.set_font("Arial", "", 7)
    pdf.cell(
        95,
        4.2,
        "ELABORADO POR: Sr. Santiago Vasquez Fuentealba",
        border=1,
    )
    pdf.cell(30, 4.2, "DPTO.: ELECT/PREV.", border=1)
    pdf.cell(
        65,
        4.2,
        f"APLICABLE A: {limpiar_texto(ultimo.get('Cliente', ''))[:28]}",
        border=1,
        ln=True,
    )
    pdf.cell(
        95, 4.2, "REVISADO / APROBADO: SVF INGENIERIA ELECTRICA", border=1
    )
    pdf.cell(30, 4.2, "REV.: 4", border=1)
    pdf.cell(
        65, 4.2, f"FECHA: {limpiar_texto(ultimo.get('Fecha', ''))}", border=1, ln=True
    )

    pdf.set_fill_color(*COLOR_FONDO_AZUL)
    pdf.set_text_color(*COLOR_TEXTO_NAVY)
    pdf.set_font("Arial", "B", 8)
    pdf.cell(
        190,
        5.5,
        txt="Contacto: celular: +56994409694  |  email: svasquez@svfingenieria.cl  |  www.svfingenieria.cl",
        border=1,
        ln=True,
        align="C",
        fill=True,
    )
    pdf.set_text_color(0, 0, 0)

    # ==========================================================
    # 8. PÁGINA 2: ANEXO FOTOGRÁFICO NUMERADO CON COMENTARIOS
    # ==========================================================
    rutas_fotos_str = str(ultimo.get("Rutas Fotos", ""))
    comentarios_fotos_raw = str(ultimo.get("Comentarios Fotos", ""))
    if rutas_fotos_str and rutas_fotos_str != "nan":
        fotos_validas = [
            r for r in rutas_fotos_str.split("|") if r and os.path.exists(r)
        ]
        lista_coms = (
            comentarios_fotos_raw.split(" | ")
            if (
                comentarios_fotos_raw
                and comentarios_fotos_raw != "nan"
            )
            else []
        )

        if fotos_validas:
            pdf.set_auto_page_break(auto=True, margin=12)
            pdf.add_page()
            pdf.set_fill_color(*COLOR_FONDO_AZUL)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("Arial", "B", 10)
            pdf.cell(
                190,
                7,
                txt=f"ANEXO FOTOGRAFICO - PROTOCOLO N°{ultimo.get('N° Protocolo', '')}",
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
                    if y_fila_actual > 210:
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
                pdf.set_font("Arial", "B", 8)
                pdf.cell(90, 5, f"FOTO N°{idx + 1}", border=1, align="C", fill=True)

                pdf.image(ruta_f, x=x_actual + 5, y=y_fila_actual + 6.5, w=80, h=52)

                pdf.set_xy(x_actual + 1, y_fila_actual + 60)
                pdf.set_font("Arial", "", 7)
                pdf.multi_cell(88, 3.5, limpiar_texto(f"Obs: {comentario_actual}")[:115])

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