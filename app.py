import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Simulador Delivery Secuencial", layout="wide")

# --- LÓGICA DE SIMULACIÓN DE EVENTOS ---
def simular_delivery(n_pedidos, lam, mu_prep, mu_desp):
    # Tiempos entre llegadas
    t_entre = np.random.exponential(1/lam, n_pedidos)
    t_llegada = np.cumsum(t_entre)
    
    # Tiempos de proceso
    serv_prep = np.random.exponential(1/mu_prep, n_pedidos)
    serv_desp = np.random.exponential(1/mu_desp, n_pedidos)
    
    # Vectores de tiempo
    ini_prep = np.zeros(n_pedidos)
    fin_prep = np.zeros(n_pedidos)
    ini_desp = np.zeros(n_pedidos)
    fin_desp = np.zeros(n_pedidos)
    
    for i in range(n_pedidos):
        # Etapa 1: Preparación
        ini_prep[i] = t_llegada[i] if i == 0 else max(t_llegada[i], fin_prep[i-1])
        fin_prep[i] = ini_prep[i] + serv_prep[i]
        
        # Etapa 2: Despacho
        ini_desp[i] = fin_prep[i] if i == 0 else max(fin_prep[i], fin_desp[i-1])
        fin_desp[i] = ini_desp[i] + serv_desp[i]
        
    df = pd.DataFrame({
        "Pedido": range(1, n_pedidos + 1),
        "Instante Llegada": t_llegada * 60,
        "Espera Prep (min)": (ini_prep - t_llegada) * 60,
        "Fin Prep": fin_prep * 60,
        "Espera Desp (min)": (ini_desp - fin_prep) * 60,
        "Fin Despacho (Salida)": fin_desp * 60,
        "Tiempo Total (min)": (fin_desp - t_llegada) * 60
    })
    return df

# --- INTERFAZ STREAMLIT ---
st.title("📦 Optimización de Capacidad - Delivery Urbano")

with st.sidebar:
    st.header("Configuración del Sistema")
    lam = st.number_input("Tasa de Pedidos (λ) [ped/h]", value=30.0)
    mu_p = st.number_input("Tasa Preparación (μ1) [ped/h]", value=40.0)
    mu_d = st.number_input("Tasa Despacho (μ2) [ped/h]", value=36.0)
    umbral = st.number_input("Umbral Crítico (min)", value=15.0)
    n_ped = st.slider("Pedidos a simular", 50, 500, 100)

if st.button("Iniciar Análisis de Operaciones"):
    df_sim = simular_delivery(n_ped, lam/60, mu_p/60, mu_d/60)
    
    # Métricas
    t_prom = df_sim["Tiempo Total (min)"].mean()
    ped_criticos = (df_sim["Tiempo Total (min)"] > umbral).mean()
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Tiempo Total Promedio", f"{t_prom:.2f} min")
    c2.metric("% Pedidos Críticos", f"{ped_criticos:.2%}")
    c3.metric("Utilización Despacho", f"{(lam/mu_d):.1%}")

    # Visualizaciones
    st.subheader("📊 Análisis de Tiempos")
    fig_hist = px.histogram(df_sim, x="Tiempo Total (min)", nbins=20, 
                             title="Distribución del Tiempo Total del Pedido",
                             color_discrete_sequence=['skyblue'])
    fig_hist.add_vline(x=umbral, line_dash="dash", line_color="red", annotation_text="Umbral")
    st.plotly_chart(fig_hist)

    # Tabla de Eventos (Punto 3 Parte B)
    st.subheader("📋 Registro Detallado de Simulación")
    st.dataframe(df_sim.head(20)) # Mostramos los primeros 20 para legibilidad

    # Recomendación Automática (Punto 6 Parte B)
    st.subheader("💡 Recomendación Técnica")
    if t_prom > umbral:
        if mu_d < mu_p:
            st.error(f"CUELLO DE BOTELLA DETECTADO: Etapa de Despacho. Se recomienda aumentar el número de repartidores.")
        else:
            st.error(f"CUELLO DE BOTELLA DETECTADO: Etapa de Preparación. Se recomienda aumentar la capacidad de cocina.")
    else:
        st.success("El sistema opera dentro de los estándares de calidad establecidos.")