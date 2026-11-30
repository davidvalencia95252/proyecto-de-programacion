import streamlit as st
import pandas as pd
import plotly.express as px

# Paleta de colores solicitada (Color Hunt)
COLORS = ["#131B2B", "#2F4A63", "#5B91A3", "#CFEAE0"]

st.set_page_config(
    page_title="Dashboard de Resistencia del Concreto",
    page_icon="🏗️",
    layout="wide"
)

st.markdown(f"""
<style>
    [data-testid="stSidebar"] {{
        background-color: {COLORS[0]};
    }}
    [data-testid="stSidebar"] * {{
        color: #FFFFFF;
    }}
    .resena-box {{
        background-color: #1E293B;
        border-left: 4px solid {COLORS[2]};
        border-radius: 8px;
        padding: 14px 16px;
        margin-top: 8px;
        color: #F1F5F9;
    }}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def cargar_datos():
    df = pd.read_excel("concreto_limpio.xlsx")
    df.columns = df.columns.str.strip()
    return df

try:
    df = cargar_datos()
except Exception as error:
    st.error(f"No fue posible cargar 'concreto_limpio.xlsx': {error}")
    st.stop()

# Identificación automática de columnas del dataset
col_edad = [c for c in df.columns if "edad" in c.lower()][0]
col_cemento = [c for c in df.columns if "cemento" in c.lower()][0]
col_agua = [c for c in df.columns if "agua" in c.lower()][0]
col_res = [c for c in df.columns if "res" in c.lower() or "mpa" in c.lower() or "comp" in c.lower()][0]

# Categorías limpias para filtrar y cruzar
df["Rango_Cemento"] = pd.cut(
    df[col_cemento],
    bins=[0, 250, 350, 450, 600],
    labels=["Bajo (≤250 kg/m³)", "Medio (251-350 kg/m³)", "Alto (351-450 kg/m³)", "Muy Alto (>450 kg/m³)"]
).astype(str)

df["Rango_Agua"] = pd.cut(
    df[col_agua],
    bins=[0, 160, 190, 220, 300],
    labels=["Seca (≤160 kg/m³)", "Normal (161-190 kg/m³)", "Fluida (191-220 kg/m³)", "Alta (>220 kg/m³)"]
).astype(str)

df["Tipo_Concreto"] = pd.cut(
    df[col_res],
    bins=[0, 21, 35, 50, 100],
    labels=["Baja (<21 MPa)", "Estructural (21-35 MPa)", "Alta (35-50 MPa)", "Ultra Alta (>50 MPa)"]
).astype(str)

# --- PANEL IZQUIERDO: 4 FILTROS ENCADENADOS EN CASCADA ---
st.sidebar.header("Filtros de consulta")
st.sidebar.caption("Selecciona en orden; cada filtro actualiza las opciones disponibles del siguiente.")

df_f1 = df.copy()
edades_disp = ["Todos"] + sorted(df_f1[col_edad].dropna().unique().tolist())
edad_sel = st.sidebar.selectbox("1. EDAD DE CURADO (DÍAS)", edades_disp)
if edad_sel != "Todos":
    df_f1 = df_f1[df_f1[col_edad] == edad_sel]

df_f2 = df_f1.copy()
cementos_disp = ["Todos"] + sorted([x for x in df_f2["Rango_Cemento"].unique() if x != "nan"])
cemento_sel = st.sidebar.selectbox("2. DOSIFICACIÓN DE CEMENTO", cementos_disp)
if cemento_sel != "Todos":
    df_f2 = df_f2[df_f2["Rango_Cemento"] == cemento_sel]

df_f3 = df_f2.copy()
aguas_disp = ["Todos"] + sorted([x for x in df_f3["Rango_Agua"].unique() if x != "nan"])
agua_sel = st.sidebar.selectbox("3. CONTENIDO DE AGUA", aguas_disp)
if agua_sel != "Todos":
    df_f3 = df_f3[df_f3["Rango_Agua"] == agua_sel]

df_filtrado = df_f3.copy()
res_disp = ["Todos"] + sorted([x for x in df_filtrado["Tipo_Concreto"].unique() if x != "nan"])
res_sel = st.sidebar.selectbox("4. CLASIFICACIÓN RESISTENCIA", res_disp)
if res_sel != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Tipo_Concreto"] == res_sel]

# --- ENCABEZADO Y MÉTRICAS ---
st.title("🏗️ Dashboard de Resistencia del Concreto")
st.caption("Análisis cruzado de dosificación, curado y resistencia mecánica — Ingeniería Civil")

m1, m2, m3 = st.columns(3)
m1.metric("Ensayos filtrados", f"{len(df_filtrado)}")
m2.metric("Edades evaluadas", f"{df_filtrado[col_edad].nunique()}")
m3.metric("Resistencia promedio", f"{df_filtrado[col_res].mean():.2f} MPa")

# Única tabla, iniciando oculta
with st.expander("📋 Ver / Ocultar Tabla de Datos Filtrados (Clic para desplegar)", expanded=False):
    st.dataframe(
        df_filtrado.drop(columns=["Rango_Cemento", "Rango_Agua", "Tipo_Concreto"], errors="ignore"),
        use_container_width=True
    )

# --- 4 PESTAÑAS CON ANÁLISIS CRUZADOS (EDAD VS. CADA VARIABLE) ---
tab1, tab2, tab3, tab4 = st.tabs([
    "Edad vs. Cemento",
    "Edad vs. Agua",
    "Edad vs. Tipo de Concreto",
    "Edad vs. Resistencia (MPa)"
])

with tab1:
    st.subheader("Análisis Cruzado: Edad de Curado vs. Dosificación de Cemento")
    df_g1 = df_filtrado.groupby([col_edad, "Rango_Cemento"], as_index=False).size()
    fig1 = px.bar(
        df_g1, x=col_edad, y="size", color="Rango_Cemento",
        barmode="group", color_discrete_sequence=COLORS,
        labels={col_edad: "Edad de curado (días)", "size": "Cantidad de ensayos", "Rango_Cemento": "Cemento"}
    )
    fig1.update_xaxes(type="category")
    st.plotly_chart(fig1, use_container_width=True)
    st.markdown(
        '<div class="resena-box"><b>Reseña técnica:</b> Muestra cómo se distribuyen las dosificaciones de cemento '
        'en cada edad de falla, permitiendo verificar qué mezclas ricas en cemento se evalúan a edades tempranas o tardías.</div>',
        unsafe_allow_html=True
    )

with tab2:
    st.subheader("Análisis Cruzado: Edad de Curado vs. Contenido de Agua")
    df_g2 = df_filtrado.groupby([col_edad, "Rango_Agua"], as_index=False).size()
    fig2 = px.bar(
        df_g2, x=col_edad, y="size", color="Rango_Agua",
        barmode="group", color_discrete_sequence=COLORS,
        labels={col_edad: "Edad de curado (días)", "size": "Cantidad de ensayos", "Rango_Agua": "Agua"}
    )
    fig2.update_xaxes(type="category")
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown(
        '<div class="resena-box"><b>Reseña técnica:</b> Compara la cantidad de agua empleada en cada etapa de curado; '
        'controlar el agua es indispensable para evitar porosidad y pérdida de resistencia final.</div>',
        unsafe_allow_html=True
    )

with tab3:
    st.subheader("Análisis Cruzado: Edad de Curado vs. Clasificación Estructural")
    df_g3 = df_filtrado.groupby([col_edad, "Tipo_Concreto"], as_index=False).size()
    fig3 = px.bar(
        df_g3, x=col_edad, y="size", color="Tipo_Concreto",
        barmode="stack", color_discrete_sequence=COLORS,
        labels={col_edad: "Edad de curado (días)", "size": "Cantidad de ensayos", "Tipo_Concreto": "Clasificación"}
    )
    fig3.update_xaxes(type="category")
    st.plotly_chart(fig3, use_container_width=True)
    st.markdown(
        '<div class="resena-box"><b>Reseña técnica:</b> Evidencia cómo a edades tempranas (1 a 7 días) predominan '
        'resistencias bajas, mientras que a partir de los 28 días las mezclas alcanzan rangos estructurales y de alta resistencia.</div>',
        unsafe_allow_html=True
    )

with tab4:
    st.subheader("Análisis Cruzado: Edad de Curado vs. Resistencia Promedio (MPa)")
    df_g4 = df_filtrado.groupby(col_edad, as_index=False)[col_res].mean()
    fig4 = px.bar(
        df_g4, x=col_edad, y=col_res,
        color_discrete_sequence=[COLORS[2]],
        labels={col_edad: "Edad de curado (días)", col_res: "Resistencia promedio (MPa)"}
    )
    fig4.update_xaxes(type="category")
    st.plotly_chart(fig4, use_container_width=True)
    st.markdown(
        '<div class="resena-box"><b>Reseña técnica:</b> Confirma la curva clásica de hidratación del cemento: '
        'crecimiento acelerado hasta los 28 días y estabilización progresiva hacia los 365 días.</div>',
        unsafe_allow_html=True
    )