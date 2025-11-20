import streamlit as st
import pandas as pd
from datetime import datetime
import os
import time

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Registro de Botellas", page_icon="🌱", layout="centered")

archivo_csv = 'registro_reciclaje.csv'

# --- FUNCIONES DE BASE DE DATOS ---
def guardar_registro(email):
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    hora_actual = datetime.now().strftime("%H:%M:%S")
    
    if not os.path.isfile(archivo_csv):
        df = pd.DataFrame(columns=["email", "fecha", "hora"])
        df.to_csv(archivo_csv, index=False)
    
    nuevo_dato = pd.DataFrame({"email": [email], "fecha": [fecha_hoy], "hora": [hora_actual]})
    nuevo_dato.to_csv(archivo_csv, mode='a', header=False, index=False)

def verificar_limite(email):
    if not os.path.isfile(archivo_csv):
        return 0
    try:
        df = pd.read_csv(archivo_csv)
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        conteo = df[(df['email'] == email) & (df['fecha'] == fecha_hoy)]
        return len(conteo)
    except pd.errors.EmptyDataError:
        return 0

# --- FUNCIÓN PARA REINICIAR TODO ---
def reiniciar_app():
    st.session_state.exito = False  # Apagar modo celebración
    st.session_state.email_input = ""  # Borrar correo
    st.rerun() # Recargar página

# ==========================================
# INICIALIZAR ESTADOS DE MEMORIA
# ==========================================
if 'email_input' not in st.session_state:
    st.session_state.email_input = ""
if 'exito' not in st.session_state:
    st.session_state.exito = False # Variable para saber si estamos celebrando

# ==========================================
# ZONA DE ADMINISTRADOR
# ==========================================
with st.sidebar:
    st.header("🔒 Admin")
    password = st.text_input("Contraseña:", type="password")
    if password == "admin123":  
        st.success("Acceso Correcto")
        if os.path.isfile(archivo_csv):
            df = pd.read_csv(archivo_csv)
            st.markdown("### 🏆 Ranking")
            ranking = df['email'].value_counts().reset_index()
            ranking.columns = ['Correo', 'Total Botellas']
            st.dataframe(ranking, use_container_width=True)
            st.markdown("### 📂 Historial")
            st.dataframe(df)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("Descargar CSV", csv, "reciclaje.csv", "text/csv")

# ==========================================
# LÓGICA PRINCIPAL DE PANTALLAS
# ==========================================

# --- PANTALLA 1: CELEBRACIÓN (SI YA REGISTRÓ) ---
if st.session_state.exito:
    st.balloons() # ¡GLOBOS! 🎈
    
    st.markdown("""
    <div style="text-align: center;">
        <h1>🌟 ¡GRACIAS INFINITAS! 🌟</h1>
        <h3>♻️ Tu acción de hoy hace la diferencia.</h3>
        <p style="font-size: 18px;">
            Has contribuido a reducir la huella de carbono de nuestro campus.<br>
            El planeta te sonríe gracias a tu esfuerzo.
        </p>
        <h1>🌳💚🌍</h1>
    </div>
    """, unsafe_allow_html=True)
    
    st.write("") # Espacio vacío
    st.write("") 
    
    # BOTÓN GIGANTE PARA VOLVER
    if st.button("🔄 VOLVER AL INICIO (Siguiente Alumno)", type="primary", use_container_width=True):
        reiniciar_app()

# --- PANTALLA 2: FORMULARIO NORMAL (SI NO HA REGISTRADO AÚN) ---
else:
    st.title("🌱 Registro de Botellas") 
    st.markdown("¡Hola! Gracias por contribuir a un campus más verde.")

    email = st.text_input("Ingresa tu correo institucional:", key="email_input", placeholder="ejemplo@universidad.edu.pe")

    if email:
        cantidad_hoy = verificar_limite(email)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric(label="Tu progreso hoy", value=f"{cantidad_hoy} / 2 Botellas")

        if cantidad_hoy >= 2:
            st.warning("🎉 ¡Meta diaria cumplida!")
            st.success("Has reciclado el máximo de 2 botellas por hoy.")
            st.markdown("---")
            # Botón para limpiar si ya cumplió la meta sin subir foto
            if st.button("🔄 Volver al Inicio", use_container_width=True):
                reiniciar_app()

        else:
            st.info("📸 Sube tu evidencia abajo:")
            
            tab1, tab2 = st.tabs(["📷 Usar Cámara", "📁 Subir Archivo"])
            
            imagen_final = None
            
            with tab1:
                foto_camara = st.camera_input("Toma la foto")
                if foto_camara:
                    imagen_final = foto_camara
                    
            with tab2:
                foto_archivo = st.file_uploader("Sube una imagen", type=['png', 'jpg', 'jpeg'])
                if foto_archivo:
                    imagen_final = foto_archivo

            if imagen_final is not None:
                if st.button("✅ Registrar Botella", type="primary", use_container_width=True):
                    guardar_registro(email)
                    # ACTIVAMOS LA PANTALLA DE ÉXITO
                    st.session_state.exito = True 
                    st.rerun()
