import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --- 1. CONFIGURACIÓN INICIAL ---
st.set_page_config(
    page_title="SGA-Platino 4.0",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. GENERACIÓN DE DATOS (BACKEND SIMULADO) ---
@st.cache_data
def generar_datos_simulados(dias=30):
    fechas = pd.date_range(end=datetime.now(), periods=dias*24, freq='H')
    
    # Simulación de variables
    ph = np.random.normal(loc=9.5, scale=0.3, size=len(fechas))
    # Inyectar fallas
    indices_falla = np.random.choice(range(len(fechas)), size=5, replace=False)
    ph[indices_falla] = np.random.uniform(6.5, 7.8, size=5)
    
    temp = np.random.normal(loc=65, scale=3, size=len(fechas))
    
    consumo_teorico = np.random.uniform(10, 12, size=len(fechas))
    consumo_real = consumo_teorico * np.random.uniform(0.95, 1.02, size=len(fechas))
    
    flujo_agua = np.cumsum(np.random.uniform(0.5, 0.8, size=len(fechas)))
    saturacion_filtro = (flujo_agua % 100)
    
    df = pd.DataFrame({
        'Fecha': fechas,
        'pH': ph,
        'Temperatura': temp,
        'Pt_Teorico_g': consumo_teorico,
        'Pt_Real_g': consumo_real,
        'Saturacion_Filtro': saturacion_filtro
    })
    return df

df = generar_datos_simulados()

# --- 3. BARRA LATERAL ---
st.sidebar.header("🏭 SGA-Platino")
st.sidebar.markdown("Sistema de Gestión Ambiental")
st.sidebar.markdown("---")

modo = st.sidebar.radio(
    "Módulos:",
    ["1. Monitor Operacional", "2. Balance de Recursos", "3. Cumplimiento Normativo"]
)

st.sidebar.markdown("---")
st.sidebar.success("🟢 Servidor: EN LÍNEA")
st.sidebar.caption("v4.0 | Conexión: D.S. 609")

# --- 4. FUNCIÓN DE ESTILO PARA GRÁFICOS ---
# Esto hace que los gráficos sean transparentes y se adapten al fondo (blanco o negro)
def estilo_grafico(figura, titulo):
    figura.update_layout(
        title=titulo,
        paper_bgcolor='rgba(0,0,0,0)', # Fondo transparente
        plot_bgcolor='rgba(0,0,0,0)',  # Fondo transparente
        font=dict(family="Sans Serif"),
        margin=dict(l=20, r=20, t=40, b=20),
        hovermode="x unified"
    )
    figura.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    figura.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(128,128,128,0.2)')
    return figura

# --- 5. CUERPO DEL DASHBOARD ---

st.title("📈 Panel de Control Ambiental")
st.markdown("**Proceso:** Catalizadores de Platino (Patente MXPA01009978A)")
st.markdown("---")

# === MÓDULO 1: MONITOR OPERACIONAL ===
if modo == "1. Monitor Operacional":
    st.subheader("1. Variables Críticas (Tiempo Real)")
    
    last = df.iloc[-1]
    
    # Tarjetas de KPI Nativas (Se adaptan solas)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("pH Solución", f"{last['pH']:.2f}", "Normal" if 8 <= last['pH'] <= 12 else "-Crítico")
    c2.metric("Temperatura", f"{last['Temperatura']:.1f} °C", "Estable")
    c3.metric("Bomba Dosificadora", "ACTIVA", delta_color="off")
    
    if last['pH'] < 8:
        c4.error("ALERTA: Riesgo Lodos")
    else:
        c4.success("Estado: Óptimo")

    st.markdown("### Tendencias Históricas")
    
    g1, g2 = st.columns(2)
    
    with g1:
        fig_ph = go.Figure()
        fig_ph.add_trace(go.Scatter(x=df['Fecha'].tail(100), y=df['pH'].tail(100), mode='lines', name='pH', line=dict(color='#3366CC', width=2)))
        # Líneas límite
        fig_ph.add_hline(y=8, line_dash="dot", line_color="red", annotation_text="Min (8.0)")
        fig_ph.add_hline(y=12, line_dash="dot", line_color="red", annotation_text="Max (12.0)")
        
        st.plotly_chart(estilo_grafico(fig_ph, "Evolución de pH"), use_container_width=True)

    with g2:
        fig_temp = go.Figure()
        fig_temp.add_trace(go.Scatter(x=df['Fecha'].tail(100), y=df['Temperatura'].tail(100), mode='lines', name='Temp', line=dict(color='#FF9900', width=2)))
        fig_temp.add_hline(y=85, line_dash="dot", line_color="orange", annotation_text="Max (85°C)")
        
        st.plotly_chart(estilo_grafico(fig_temp, "Control Térmico"), use_container_width=True)

# === MÓDULO 2: BALANCE DE RECURSOS ===
elif modo == "2. Balance de Recursos":
    st.subheader("2. Ecoeficiencia y Economía Circular")
    
    total_real = df['Pt_Real_g'].sum()
    total_teorico = df['Pt_Teorico_g'].sum()
    ahorro = total_teorico - total_real
    
    k1, k2, k3 = st.columns(3)
    k1.metric("Consumo Real Platino", f"{total_real/1000:.2f} kg")
    k2.metric("Ahorro (Estrategia R2)", f"{abs(ahorro):.2f} g", delta="Recuperado")
    k3.metric("Eficiencia del Baño", "98.8%")

    st.markdown("### Comparativa de Consumo")
    df_dia = df.resample('D', on='Fecha').sum().reset_index().tail(14)
    
    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(x=df_dia['Fecha'], y=df_dia['Pt_Teorico_g'], name='Sin Mejora (Lineal)', marker_color='gray'))
    fig_bar.add_trace(go.Bar(x=df_dia['Fecha'], y=df_dia['Pt_Real_g'], name='Con Mejora (Circular)', marker_color='#109618'))
    
    fig_bar.update_layout(barmode='group')
    st.plotly_chart(estilo_grafico(fig_bar, "Ahorro de Material Crítico (g)"), use_container_width=True)
    
    st.info("ℹ️ El sistema de dosificación dinámica está operando correctamente.")

# === MÓDULO 3: CUMPLIMIENTO NORMATIVO ===
elif modo == "3. Cumplimiento Normativo":
    st.subheader("3. Gestión de Efluentes & ISO 14001")
    
    c_iso1, c_iso2 = st.columns([1, 2])
    
    with c_iso1:
        st.markdown("##### Saturación Filtro Intercambio Iónico")
        nivel = df.iloc[-1]['Saturacion_Filtro']
        
        fig_g = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = nivel,
            number = {'suffix': "%"},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "#3366CC"},
                'steps': [
                    {'range': [0, 80], 'color': "rgba(0,0,0,0.1)"}, # Gris transparente
                    {'range': [80, 100], 'color': "rgba(255,0,0,0.2)"}], # Rojo transparente
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90}}
        ))
        # Ajustar tamaño para que se vea bien
        fig_g.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20), paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_g, use_container_width=True)
        
        if nivel > 90:
            st.warning("⚠️ MANTENIMIENTO REQUERIDO")
        else:
            st.success("✅ OPERACIÓN NORMAL")

    with c_iso2:
        st.markdown("##### 📋 Log de Auditoría (Exportable)")
        
        log_data = df[df['pH'] < 8][['Fecha', 'pH', 'Temperatura']].copy()
        log_data['Incidente'] = "Riesgo Precipitación"
        log_data['Acción Correctiva'] = "Dosificación Automática"
        
        st.dataframe(log_data.tail(8), use_container_width=True)
        
        st.download_button(
            "📥 Descargar CSV para Auditoría",
            data=log_data.to_csv().encode('utf-8'),
            file_name="auditoria_ambiental.csv",
            mime="text/csv"
        )

# --- FOOTER SIMPLE ---
st.markdown("---")
st.caption("SGA-Platino 4.0 © 2025 | Universidad Tecnológica Metropolitana")