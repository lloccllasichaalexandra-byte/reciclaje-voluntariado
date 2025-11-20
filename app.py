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

# --- FUNCIÓN PARA BORRAR BASE DE DATOS (PELIGRO) ---
def borrar_todo():
    if os.path.isfile(archivo_csv):
        # No borramos el archivo, sino que lo sobrescribimos vacío (solo cabeceras)
        df = pd.DataFrame(columns=["email", "fecha", "hora"])
        df.to_csv(archivo_csv, index=False)

# --- FUNCIÓN PARA REINICIAR APP ---
def reiniciar_app():
    st.session_state.exito = False  
    st.session_state.email_input = ""  
    st.rerun() 

# ==========================================
# INICIALIZAR ESTADOS
# ==========================================
if 'email_input' not in st.session_state:
    st.session_state.email_input = ""
if 'exito' not in st.session_state:
    st.session_state.exito = False

# ==========================================
# ZONA DE ADMINISTRADOR
# ==========================================
with st.sidebar:
    st.header("🔒 Admin")
    password = st.text_input("Contraseña:", type="password")
    
    if password == "admin123":  
        st.success("Acceso Correcto")
        
        # --- MOSTRAR DATOS ---
        if os.path.isfile(archivo_csv):
            try:
                df = pd.read_csv(archivo_csv)
                if not df.empty:
                    st.markdown("### 🏆 Ranking")
                    ranking = df['email'].value_counts().reset_index()
                    ranking.columns = ['Correo', 'Total Botellas']
                    st.dataframe(ranking, use_container_width=True)
                    
                    st.markdown("### 📂 Historial")
                    st.dataframe(df)
                    
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button("Descargar CSV", csv, "reciclaje.csv", "text/csv")
                else:
                    st.info("La base de datos está vacía.")
            except pd.errors.EmptyDataError:
                st.info("La base de datos está vacía.")
        else:
            st.warning("No existe archivo de datos aún.")

        # --- ZONA DE PELIGRO (AL FINAL Y PROTEGIDA) ---
        st.markdown("---") # Separador visual
        st.write("⚠️ **Zona de Peligro**")
        
        # Paso 1: Expander (Menú oculto)
        with st.expander("🗑️ Borrar TODA la base de datos"):
            st.warning("¡Cuidado! Esta acción eliminará todos los registros y el ranking. No se puede deshacer.")
            
            # Paso 2: Checkbox de seguridad
            confirmacion = st.checkbox("Estoy seguro de eliminar todo")
            
            # Paso 3: Botón Rojo
            if confirmacion:
                if st.button("🔥 ELIMINAR DEFINITIVAMENTE", type="primary"):
                    borrar_todo()
                    st.success("Base de datos reiniciada correctamente.")
                    time.sleep(1)
                    st.rerun()

# ==========================================
# LÓGICA PRINCIPAL (USUARIO)
# ==========================================
if st.session_state.exito:
    st.balloons() 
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
    
    st.write("") 
    st.write("") 
    if st.button("🔄 VOLVER AL INICIO (Siguiente Alumno)", type="primary", use_container_width=True):
        reiniciar_app()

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
                    st.session_state.exito = True 
                    st.rerun()
