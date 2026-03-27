import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from datetime import date

# =========================================================
# CONFIGURACIÓN GENERAL
# =========================================================
st.set_page_config(
    page_title="Proyecto Final - Plataforma Delivery",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CARGAR CSS
# =========================================================
def load_css(file_name):
    with open(file_name, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("styles/style.css")

# =========================================================
# CONEXIÓN A POSTGRESQL
# =========================================================
engine = create_engine(
    "postgresql+psycopg2://postgres:12345@localhost:5432/alimentos",
    future=True
)

# =========================================================
# FUNCIONES DE APOYO
# =========================================================
def mostrar_insight(titulo, texto):
    st.markdown(f"""
    <div class="insight-box">
        <div class="insight-title">{titulo}</div>
        <div>{texto}</div>
    </div>
    """, unsafe_allow_html=True)

def mostrar_kpi(titulo, valor, icono="📊"):
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">{icono}</div>
        <h3>{titulo}</h3>
        <h2>{valor}</h2>
    </div>
    """, unsafe_allow_html=True)

def ordenar_meses(df, columna="mes"):
    if columna in df.columns:
        try:
            return df.sort_values(columna)
        except Exception:
            return df
    return df

def mostrar_grafico_en_expander(titulo, fig):
    with st.expander(titulo, expanded=True):
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# FUNCIONES DE CARGA
# =========================================================
@st.cache_data
def cargar_olap_rentabilidad(fecha_inicio, fecha_fin):
    query = text("""
        SELECT *
        FROM fn_olap_rentabilidad_categoria_tiempo(:fecha_inicio, :fecha_fin)
    """)
    return pd.read_sql(query, engine, params={
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin
    })

@st.cache_data
def cargar_olap_eficiencia(fecha_inicio, fecha_fin):
    query = text("""
        SELECT *
        FROM fn_olap_eficiencia_entregas(:fecha_inicio, :fecha_fin)
    """)
    return pd.read_sql(query, engine, params={
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin
    })

@st.cache_data
def cargar_olap_promociones(fecha_inicio, fecha_fin):
    query = text("""
        SELECT *
        FROM fn_olap_rendimiento_promocional(:fecha_inicio, :fecha_fin)
    """)
    return pd.read_sql(query, engine, params={
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin
    })

@st.cache_data
def cargar_olap_satisfaccion():
    query = text("""
        SELECT *
        FROM fn_olap_satisfaccion_restaurante()
    """)
    return pd.read_sql(query, engine)

@st.cache_data
def cargar_olap_inventario():
    query = text("""
        SELECT *
        FROM fn_olap_inventario_compras()
    """)
    return pd.read_sql(query, engine)

# =========================================================
# SIDEBAR
# =========================================================
st.sidebar.markdown("<h1 class='sidebar-title'>📦 Analítica Delivery</h1>", unsafe_allow_html=True)
st.sidebar.markdown(
    "<p class='sidebar-subtitle'>Sistema analítico OLAP para la evaluación estratégica de una plataforma delivery</p>",
    unsafe_allow_html=True
)

pagina = st.sidebar.radio(
    "Navegación",
    ["🏠 Portada", "📊 Dashboard Analítico"]
)

st.sidebar.markdown("<div class='sidebar-section'><h3>📅 Parámetros generales</h3></div>", unsafe_allow_html=True)
fecha_inicio = st.sidebar.date_input("Fecha inicio", value=date(2025, 1, 1))
fecha_fin = st.sidebar.date_input("Fecha fin", value=date(2026, 12, 31))

if fecha_inicio > fecha_fin:
    st.sidebar.error("La fecha inicio no puede ser mayor a la fecha fin.")
    st.stop()

# =========================================================
# CARGA DE DATOS
# =========================================================
df_rentabilidad = cargar_olap_rentabilidad(fecha_inicio, fecha_fin)
df_eficiencia = cargar_olap_eficiencia(fecha_inicio, fecha_fin)
df_promociones = cargar_olap_promociones(fecha_inicio, fecha_fin)
df_satisfaccion = cargar_olap_satisfaccion()
df_inventario = cargar_olap_inventario()

# =========================================================
# FILTROS
# =========================================================
opciones_categoria = ["Todas"]
if not df_rentabilidad.empty and "tipo_proveedor" in df_rentabilidad.columns:
    opciones_categoria += sorted(df_rentabilidad["tipo_proveedor"].dropna().astype(str).unique().tolist())

opciones_vehiculo = ["Todos"]
if not df_eficiencia.empty and "tipo_vehiculo" in df_eficiencia.columns:
    opciones_vehiculo += sorted(df_eficiencia["tipo_vehiculo"].dropna().astype(str).unique().tolist())

opciones_segmento = ["Todos"]
if not df_promociones.empty and "segmento_promocion" in df_promociones.columns:
    opciones_segmento += sorted(df_promociones["segmento_promocion"].dropna().astype(str).unique().tolist())

opciones_estado_menu = ["Todos"]
if not df_satisfaccion.empty and "estado_menu" in df_satisfaccion.columns:
    opciones_estado_menu += sorted(df_satisfaccion["estado_menu"].dropna().astype(str).unique().tolist())

opciones_proveedor = ["Todos"]
if not df_inventario.empty and "proveedor" in df_inventario.columns:
    opciones_proveedor += sorted(df_inventario["proveedor"].dropna().astype(str).unique().tolist())

st.sidebar.markdown("<div class='sidebar-section'><h3>🎛 Filtros globales</h3></div>", unsafe_allow_html=True)

categoria_global = st.sidebar.selectbox("Categoría / tipo proveedor", opciones_categoria)
vehiculo_global = st.sidebar.selectbox("Tipo de vehículo", opciones_vehiculo)
segmento_global = st.sidebar.selectbox("Segmento promocional", opciones_segmento)
estado_menu_global = st.sidebar.selectbox("Estado del menú", opciones_estado_menu)
proveedor_global = st.sidebar.selectbox("Proveedor", opciones_proveedor)

# =========================================================
# APLICAR FILTROS
# =========================================================
if categoria_global != "Todas" and not df_rentabilidad.empty:
    df_rentabilidad = df_rentabilidad[df_rentabilidad["tipo_proveedor"] == categoria_global]

if vehiculo_global != "Todos" and not df_eficiencia.empty:
    df_eficiencia = df_eficiencia[df_eficiencia["tipo_vehiculo"] == vehiculo_global]

if segmento_global != "Todos" and not df_promociones.empty:
    df_promociones = df_promociones[df_promociones["segmento_promocion"] == segmento_global]

if estado_menu_global != "Todos" and not df_satisfaccion.empty:
    df_satisfaccion = df_satisfaccion[df_satisfaccion["estado_menu"] == estado_menu_global]

if proveedor_global != "Todos" and not df_inventario.empty:
    df_inventario = df_inventario[df_inventario["proveedor"] == proveedor_global]

# =========================================================
# PORTADA
# =========================================================
if pagina == "🏠 Portada":
    st.markdown("""
    <div class="cover-page">
        <div class="cover-box">
            <div class="cover-badge">PROYECTO FINAL UNIVERSITARIO</div>
            <h1>Plataforma de Delivery para Restaurantes y Minimarkets</h1>
            <p class="cover-subtitle">
                Base de Datos II
            </p>


                    MELANI FERNANDEZ
                    WENDY HERRERA
                    ARIANA ROJAS
                    LUCIANA UREY



                    Este proyecto permite analizar rentabilidad, eficiencia logística,
                    promociones, satisfacción del cliente e inventario dentro de una
                    plataforma de delivery de restaurantes y minimarkets.

    </div>
    """, unsafe_allow_html=True)

# =========================================================
# DASHBOARD
# =========================================================
else:
    st.markdown("""
    <div class="hero-section">
        <div class="hero-text">
            <h1>Dashboard OLAP de Plataforma Delivery</h1>
            <p>
                Visualización analítica para el estudio de rentabilidad,
                entregas, promociones, satisfacción del cliente e inventario.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # KPIs
    total_ventas = df_rentabilidad["total_ventas"].sum() if not df_rentabilidad.empty else 0
    total_unidades = df_rentabilidad["total_unidades"].sum() if not df_rentabilidad.empty else 0
    total_pedidos = df_rentabilidad["cantidad_pedidos"].sum() if not df_rentabilidad.empty else 0
    promedio_satisfaccion = df_satisfaccion["calificacion_promedio"].mean() if not df_satisfaccion.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        mostrar_kpi("Total ventas", f"Bs {total_ventas:,.2f}", "💰")
    with c2:
        mostrar_kpi("Unidades vendidas", f"{total_unidades:,.0f}", "📦")
    with c3:
        mostrar_kpi("Pedidos analizados", f"{total_pedidos:,.0f}", "🧾")
    with c4:
        mostrar_kpi("Satisfacción promedio", f"{promedio_satisfaccion:,.2f}", "⭐")

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Rentabilidad",
        "🚚 Entregas",
        "🎟 Promociones",
        "⭐ Satisfacción",
        "📦 Inventario"
    ])

    # RENTABILIDAD
    with tab1:
        st.markdown("<h2 class='section-title'>Cubo de rentabilidad por categoría y tiempo</h2>", unsafe_allow_html=True)
        st.markdown("<p class='section-subtitle'>Análisis del comportamiento comercial según periodo y tipo de proveedor.</p>", unsafe_allow_html=True)

        if not df_rentabilidad.empty:
            df_mes = df_rentabilidad.groupby("mes", as_index=False)[["total_ventas", "total_unidades", "cantidad_pedidos"]].sum()
            df_mes = ordenar_meses(df_mes, "mes")
            df_cat = df_rentabilidad.groupby("tipo_proveedor", as_index=False)[["total_ventas", "total_unidades", "cantidad_pedidos"]].sum()

            mejor_mes = df_mes.loc[df_mes["total_ventas"].idxmax(), "mes"]
            mostrar_insight("📌 Hallazgo principal", f"El mes con mayor nivel de ventas fue <b>{int(mejor_mes)}</b>.")

            fig1 = px.bar(df_mes, x="mes", y="total_ventas", title="Ventas mensuales", color="total_ventas", color_continuous_scale="PuBu")
            fig1.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Ventas mensuales", fig1)

            fig2 = px.bar(df_cat.sort_values("total_ventas", ascending=True), x="total_ventas", y="tipo_proveedor",
                          orientation="h", title="Ventas por tipo de proveedor", color="total_ventas", color_continuous_scale="Teal")
            fig2.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Ventas por tipo de proveedor", fig2)

            fig3 = px.pie(df_cat, names="tipo_proveedor", values="cantidad_pedidos", hole=0.5,
                          title="Participación de pedidos por proveedor", color_discrete_sequence=px.colors.qualitative.Pastel)
            fig3.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Participación de pedidos por proveedor", fig3)

            fig4 = px.scatter(df_cat, x="cantidad_pedidos", y="total_ventas", size="total_unidades",
                              color="tipo_proveedor", hover_name="tipo_proveedor",
                              title="Relación entre pedidos, ventas y unidades")
            fig4.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Relación entre pedidos, ventas y unidades", fig4)

            with st.expander("Ver tabla de rentabilidad"):
                st.dataframe(df_rentabilidad, use_container_width=True)
        else:
            st.warning("No hay datos para mostrar en este OLAP.")

    # ENTREGAS
    with tab2:
        st.markdown("<h2 class='section-title'>Análisis de eficiencia en entregas</h2>", unsafe_allow_html=True)
        st.markdown("<p class='section-subtitle'>Evaluación del desempeño logístico de repartidores y vehículos.</p>", unsafe_allow_html=True)

        if not df_eficiencia.empty:
            df_eficiencia = df_eficiencia.copy()
            df_eficiencia["tasa_cumplimiento"] = (
                df_eficiencia["entregados"] / df_eficiencia["cantidad_pedidos"].replace(0, pd.NA)
            ).fillna(0) * 100

            mejor_rep = df_eficiencia.loc[df_eficiencia["tasa_cumplimiento"].idxmax(), "nombre_repartidor"]
            mostrar_insight("🚚 Hallazgo principal", f"El repartidor con mejor tasa de cumplimiento es <b>{mejor_rep}</b>.")

            fig1 = px.bar(df_eficiencia.sort_values("cantidad_pedidos", ascending=False),
                          x="nombre_repartidor", y="cantidad_pedidos", color="tipo_vehiculo",
                          title="Pedidos por repartidor", color_discrete_sequence=px.colors.qualitative.Bold)
            fig1.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Pedidos por repartidor", fig1)

            fig2 = px.line(df_eficiencia.sort_values("tiempo_promedio_dias"),
                           x="nombre_repartidor", y="tiempo_promedio_dias", markers=True,
                           title="Tiempo promedio de entrega", color_discrete_sequence=["#7c3aed"])
            fig2.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Tiempo promedio de entrega", fig2)

            fig3 = px.bar(df_eficiencia, x="nombre_repartidor", y="tasa_cumplimiento",
                          color="tasa_cumplimiento", title="Tasa de cumplimiento (%)", color_continuous_scale="Mint")
            fig3.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Tasa de cumplimiento", fig3)

            fig4 = px.scatter(df_eficiencia, x="cancelados", y="entregados",
                              size="cantidad_pedidos", color="tipo_vehiculo",
                              hover_name="nombre_repartidor", title="Entregas vs cancelaciones")
            fig4.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Entregas vs cancelaciones", fig4)

            with st.expander("Ver tabla de entregas"):
                st.dataframe(df_eficiencia, use_container_width=True)
        else:
            st.warning("No hay datos para mostrar en este OLAP.")

    # PROMOCIONES
    with tab3:
        st.markdown("<h2 class='section-title'>Rendimiento promocional por periodo y canal</h2>", unsafe_allow_html=True)
        st.markdown("<p class='section-subtitle'>Análisis del efecto de descuentos según método de entrega y segmento promocional.</p>", unsafe_allow_html=True)

        if not df_promociones.empty:
            df_mes_promo = df_promociones.groupby(["mes", "segmento_promocion"], as_index=False)[["total_ventas"]].sum()
            df_metodo = df_promociones.groupby("metodo_entrega", as_index=False)[["ticket_promedio"]].mean()
            df_vigencia = df_promociones.groupby("vigencia_promocion", as_index=False)[["cantidad_pedidos"]].sum()
            df_segmento = df_promociones.groupby("segmento_promocion", as_index=False)[["ingreso_neto_estimado"]].mean()

            mejor_segmento = df_segmento.loc[df_segmento["ingreso_neto_estimado"].idxmax(), "segmento_promocion"]
            mostrar_insight("🎟 Hallazgo principal", f"El segmento promocional con mejor ingreso neto estimado es <b>{mejor_segmento}</b>.")

            fig1 = px.bar(df_mes_promo, x="mes", y="total_ventas", color="segmento_promocion",
                          barmode="group", title="Ventas por mes y segmento promocional",
                          color_discrete_sequence=px.colors.qualitative.Set2)
            fig1.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Ventas por mes y segmento promocional", fig1)

            fig2 = px.bar(df_metodo, x="metodo_entrega", y="ticket_promedio", color="metodo_entrega",
                          title="Ticket promedio por método de entrega",
                          color_discrete_sequence=px.colors.qualitative.Pastel1)
            fig2.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Ticket promedio por método de entrega", fig2)

            fig3 = px.pie(df_vigencia, names="vigencia_promocion", values="cantidad_pedidos",
                          hole=0.48, title="Participación por vigencia promocional",
                          color_discrete_sequence=["#60a5fa", "#a78bfa", "#f9a8d4"])
            fig3.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Participación por vigencia promocional", fig3)

            fig4 = px.scatter(df_promociones, x="descuento_promedio", y="ingreso_neto_estimado",
                              size="cantidad_pedidos", color="segmento_promocion",
                              symbol="metodo_entrega", title="Descuento promedio vs ingreso neto estimado")
            fig4.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Descuento promedio vs ingreso neto estimado", fig4)

            with st.expander("Ver tabla de promociones"):
                st.dataframe(df_promociones, use_container_width=True)
        else:
            st.warning("No hay datos para mostrar en este OLAP.")

    # SATISFACCION
    with tab4:
        st.markdown("<h2 class='section-title'>Satisfacción del cliente por restaurante</h2>", unsafe_allow_html=True)
        st.markdown("<p class='section-subtitle'>Percepción del servicio y comportamiento de reseñas por restaurante.</p>", unsafe_allow_html=True)

        if not df_satisfaccion.empty:
            mejor_rest = df_satisfaccion.loc[df_satisfaccion["calificacion_promedio"].idxmax(), "restaurante"]
            mostrar_insight("⭐ Hallazgo principal", f"El restaurante con mejor calificación promedio es <b>{mejor_rest}</b>.")

            fig1 = px.bar(df_satisfaccion.sort_values("calificacion_promedio", ascending=False),
                          x="restaurante", y="calificacion_promedio", color="estado_menu",
                          title="Calificación promedio por restaurante",
                          color_discrete_sequence=px.colors.qualitative.Safe)
            fig1.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Calificación promedio por restaurante", fig1)

            fig2 = px.bar(df_satisfaccion.sort_values("cantidad_resenas", ascending=False),
                          x="restaurante", y="cantidad_resenas", color="cantidad_resenas",
                          title="Cantidad de reseñas por restaurante", color_continuous_scale="Sunset")
            fig2.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Cantidad de reseñas por restaurante", fig2)

            fig3 = px.pie(df_satisfaccion, names="estado_menu", values="cantidad_resenas",
                          hole=0.48, title="Distribución de reseñas por estado del menú",
                          color_discrete_sequence=px.colors.qualitative.Set3)
            fig3.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Distribución de reseñas por estado del menú", fig3)

            fig4 = px.scatter(df_satisfaccion, x="cantidad_resenas", y="calificacion_promedio",
                              size="cantidad_resenas", color="estado_menu",
                              hover_name="restaurante", title="Reseñas vs calificación")
            fig4.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Reseñas vs calificación", fig4)

            with st.expander("Ver tabla de satisfacción"):
                st.dataframe(df_satisfaccion, use_container_width=True)
        else:
            st.warning("No hay datos para mostrar en este OLAP.")

    # INVENTARIO
    with tab5:
        st.markdown("<h2 class='section-title'>Gestión de inventarios y compras</h2>", unsafe_allow_html=True)
        st.markdown("<p class='section-subtitle'>Análisis del equilibrio entre abastecimiento, ventas y stock disponible.</p>", unsafe_allow_html=True)

        if not df_inventario.empty:
            producto_critico = df_inventario.loc[df_inventario["stock_actual"].idxmin(), "producto"]
            mostrar_insight("📦 Hallazgo principal", f"El producto con menor stock actual es <b>{producto_critico}</b>.")

            fig1 = px.bar(df_inventario.sort_values("stock_actual", ascending=False),
                          x="producto", y="stock_actual", color="proveedor",
                          title="Stock actual por producto",
                          color_discrete_sequence=px.colors.qualitative.Vivid)
            fig1.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Stock actual por producto", fig1)

            fig2 = px.bar(df_inventario.sort_values("total_comprado", ascending=False),
                          x="producto", y="total_comprado", color="proveedor",
                          title="Total comprado por producto",
                          color_discrete_sequence=px.colors.qualitative.Plotly)
            fig2.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Total comprado por producto", fig2)

            fig3 = px.line(df_inventario.sort_values("total_vendido", ascending=False),
                           x="producto", y="total_vendido", markers=True,
                           title="Total vendido por producto", color_discrete_sequence=["#fb7185"])
            fig3.update_layout(template="plotly_white", xaxis_tickangle=-35)
            mostrar_grafico_en_expander("Ver gráfico: Total vendido por producto", fig3)

            fig4 = px.scatter(df_inventario, x="total_comprado", y="total_vendido",
                              size="stock_actual", color="proveedor",
                              hover_name="producto", title="Compras vs ventas vs stock")
            fig4.update_layout(template="plotly_white")
            mostrar_grafico_en_expander("Ver gráfico: Compras vs ventas vs stock", fig4)

            with st.expander("Ver tabla de inventario"):
                st.dataframe(df_inventario, use_container_width=True)
        else:
            st.warning("No hay datos para mostrar en este OLAP.")

    st.markdown("""
    <div class="footer">
        <p>Proyecto final para una plataforma de delivery de restaurantes y minimarkets</p>
    </div>
    """, unsafe_allow_html=True)