import streamlit as st
import json
import pandas as pd
import plotly.express as px
from normalizer import process_transaction
from metrics import calculate_metrics

# Configuración principal de la interfaz
st.set_page_config(page_title="Dashboard de Transacciones", layout="wide")

st.title("📊 Plataforma de Análisis de Transacciones")
st.markdown("Procesamiento multifuente, normalización estricta y visualización de datos.")

# Bloque seguro para cargar datos
@st.cache_data
def load_data():
    try:
        with open("transactions.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as e:
        st.error(f"Error al leer el archivo JSON: {e}")
        return []

raw_data = load_data()

valid_txs = []
invalid_txs = []

# Procesamiento con manejo de errores (try-except)
for tx in raw_data:
    try:
        clean_item, msg = process_transaction(tx)
        if clean_item:
            valid_txs.append(clean_item)
        else:
            invalid_txs.append({"Dato Original": str(tx), "Motivo": msg})
    except Exception as e:
        invalid_txs.append({"Dato Original": str(tx), "Motivo": f"Fallo crítico: {str(e)}"})

metrics = calculate_metrics(valid_txs, len(invalid_txs))

# --- PANEL LATERAL DE FILTROS ---
st.sidebar.header("Filtros de Búsqueda")

# Convierto los datos válidos a un DataFrame de Pandas para filtrarlos fácilmente
if valid_txs:
    df_valid = pd.DataFrame([tx.dict() for tx in valid_txs])
    
    # Filtro por ID
    search_id = st.sidebar.text_input("🔍 Buscar por ID:")
    
    # Filtro por Moneda
    monedas_disponibles = df_valid["currency"].unique().tolist()
    filtro_moneda = st.sidebar.multiselect("💵 Moneda", monedas_disponibles, default=monedas_disponibles)
    
    # Filtro por Estado
    estados_disponibles = df_valid["status"].unique().tolist()
    filtro_estado = st.sidebar.multiselect("📊 Estado", estados_disponibles, default=estados_disponibles)
    
    # Aplico las lógicas de los filtros
    df_filtrado = df_valid[
        (df_valid["currency"].isin(filtro_moneda)) & 
        (df_valid["status"].isin(filtro_estado))
    ]
    if search_id:
        df_filtrado = df_filtrado[df_filtrado["id"].str.contains(search_id, case=False, na=False)]
else:
    df_filtrado = pd.DataFrame()

# --- PANEL PRINCIPAL DE MÉTRICAS ---
col1, col2, col3 = st.columns(3)
col1.metric("Total Registros Evaluados", metrics["total_processed"])
col2.metric("Transacciones Válidas ✅", metrics["valid_count"])
col3.metric("Aisladas en Cuarentena ⚠️", metrics["invalid_count"])

st.divider()

# --- GRÁFICOS VISUALES ---
st.subheader("Análisis Gráfico")
col_graph1, col_graph2 = st.columns(2)

with col_graph1:
    if not df_filtrado.empty:
        fig_status = px.bar(
            df_filtrado["status"].value_counts().reset_index(), 
            x="status", y="count", 
            title="Volumen por Estado",
            color="status"
        )
        st.plotly_chart(fig_status, use_container_width=True)

with col_graph2:
    if not df_filtrado.empty:
        fig_currency = px.pie(
            df_filtrado, 
            names="currency", 
            values="amount", 
            title="Distribución de Montos por Moneda",
            hole=0.3
        )
        st.plotly_chart(fig_currency, use_container_width=True)

st.divider()

# --- TABLAS DE DATOS ---
tab_valid, tab_invalid = st.tabs(["Listado Normalizado", "Registros en Cuarentena"])

with tab_valid:
    if not df_filtrado.empty:
        st.dataframe(df_filtrado, use_container_width=True)
    else:
        st.info("No hay transacciones que coincidan con los filtros aplicados.")

with tab_invalid:
    if invalid_txs:
        st.dataframe(pd.DataFrame(invalid_txs), use_container_width=True)
    else:
        st.success("No se detectaron datos corruptos o inválidos.")