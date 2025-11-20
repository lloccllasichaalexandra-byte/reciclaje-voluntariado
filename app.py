import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Registro de Botellas", page_icon="🌱", layout="wide")

archivo_csv = 'registro_reciclaje.csv'

# --- FUNCIÓN PARA GUARDAR DATOS ---
def guardar_registro(email):
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    hora_actual = datetime.now().strftime("%H:%M:%S")
    
    # Si el archivo no existe, crearlo con cabeceras
    if not os.path.isfile(archivo_csv):
        df = pd.DataFrame(columns=["email", "fecha", "hora"])
        df.to_csv(archivo_csv, index=False)
    
    # Cargar datos y añadir nuevo registro
    nuevo_dato = pd.DataFrame({"email": [email], "fecha": [fecha_hoy], "hora": [hora_actual]})
    nuevo_dato.to_csv(archivo_csv, mode='a', header=False, index=False)

# --- FUNCIÓN PARA VERIFICAR LÍMITE DIARIO ---
def verificar_limite(email):
    if not os.path.isfile(archivo_csv):
        return 0
    
    try:
        df = pd.read_csv(archivo_csv)
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        # Filtrar por correo y por fecha de hoy
        conteo = df[(df['email'] == email) & (df['fecha'] == fecha_hoy)]
        return len(conteo)
    except pd.errors.EmptyDataError:
        return 0

# ==========================================
# ZONA DE ADMINISTRADOR (BARRA LATERAL)
# ==========================================
with st.sidebar:
    st.header("🔒 Acceso Administrativo")
    st.write("Ingrese clave para ver reportes:")
    password = st.text_input("Contraseña:", type="password")
    
    # --- AQUÍ SE VALIDA LA CONTRASEÑA ---
    if password == "admin123":  
        st.success("✅ Acceso Correcto")
        
        if os.path.isfile(archivo_csv):
            # Leer el archivo
            df = pd.read_csv(archivo_csv)
            
            st.markdown("### 🏆 Ranking de Voluntarios")
            
            # Agrupar datos: Contar cuántas veces aparece cada correo
            ranking = df['email'].value_counts().reset_index()
            ranking.columns = ['Correo', 'Total Botellas']
            
            # Mostrar tabla bonita
            st.dataframe(ranking, use_container_width=True)
            
            st.markdown("---")
            st.markdown("### 📂 Historial Completo")
            # Mostrar todos los registros detallados
            st.dataframe(df)
            
            # Botón para descargar el reporte en Excel (CSV)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Descargar Reporte CSV",
                data=csv,
                file_name='reporte_reciclaje.csv',
                mime='text/csv',
            )
        else:
            st.warning("Aún no hay datos registrados.")
            
    elif password:
        st.error("Contraseña incorrecta")

# ==========================================
# ZONA DE USUARIO (CENTRO DE LA PANTALLA)
# ==========================================

st.title("🌱 Registro de Botellas") 
st.markdown("¡Hola! Gracias por contribuir a un campus más verde.")

email = st.text_input("Ingresa tu correo institucional:", placeholder="ejemplo@universidad.edu.pe")

if email:
    cantidad_hoy = verificar_limite(email)
    
    if cantidad_hoy >= 2:
        st.warning(f"⚠️ Has registrado {cantidad_hoy} botellas hoy.")
        st.error("🚫 Límite diario alcanzado.")
        st.markdown("### ¡Gracias por tu ayuda hoy! Vuelve mañana.")
        
    else:
        st.info(f"Llevas {cantidad_hoy} de 2 botellas permitidas hoy.")
        uploaded_file = st.file_uploader("Sube la foto de tu botella aquí:", type=['png', 'jpg', 'jpeg'])
        
        if uploaded_file is not None:
            if st.button("Registrar Reciclaje"):
                guardar_registro(email)
                st.balloons()
                st.success("¡Registro exitoso! ✅")