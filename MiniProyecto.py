import streamlit as st
#En este proyecto se busca recrear un Monitor de Canasta Básica del Ecuador 
from pathlib import Path 
import pandas as pd
import plotly.express as px 
#st.set_page_config con layout="wide"

st.set_page_config(layout = "wide", 
                   page_title = "Canasta Básica del Ecuador 2026", 
                   page_icon = "icono.png", 
                   initial_sidebar_state = "expanded")

st.title("🇪🇨 Monitor de Canasta Básica — Ecuador")

INEC_CSV = Path(__file__).parent / "canasta_ecuador.csv"

#Código para la carga del csv del INEC o archivo CSV del usuario 
st.file_uploader("Sube tu CSV del INEC", type = "csv", key = "file_uploader1")
canasta_ecuador= st.checkbox(label= "Usar datos oficiales INEC (Dic 2025)", value = True, key = "check_1" )

st.write("Por defecto, se cargan los datos oficiales de INEC (doc 2025). Si deseas usar tus propios datos, sube un archivo CSV con la misma estructura que el oficial.")

if canasta_ecuador:
    df = pd.read_csv(INEC_CSV)
elif st.session_state["file_uploader1"] is not None: 
    df = pd.read_csv(st.session_state["file_uploader1"])
else: 
    st.warning("Por favor suba el archivo CSV para continuar.")
    st.info(body="Si no se sube el csv, se detiene la ejecución del programa.", icon="🚨")
    st.stop()

if df is not None: 
   st.success(body="Se ha cargado el archivo CSV correctamente.", icon="✅")

#Código para el sidebar de configuración del proyecto

with st.sidebar:
    st.header("⚙️ Configuración")
    st.radio("Selecciona e modo de navegación", options = ["Panorama nacional", "Detalle por Ciudad", "Datos INEC"])
    ingreso_mensual =st.slider("Selecciona tu ingreso mensual", min_value = 300, max_value = 2500, value= 877, step = 10)
    region = st.selectbox("Región de Ecuador", options = ["Todas"] + df["region"].unique().tolist(), key= "region1")

    if region != "Todas": 
        df_filtrado= df[df["region"]== region]
    else: 
        df_filtrado = df

#opción para ciudades 
    ciudades_av= df_filtrado["ciudad"].unique().tolist()
    ciudad_seleccionada = st.selectbox("Seleccion ciudad de interés: ", options = ["Todas"] + ciudades_av)

    #Dataframe con ciudad de interés 
    if ciudad_seleccionada != "Todas": 
        df_filtrado = df_filtrado[df_filtrado["ciudad"]== ciudad_seleccionada]

#Opcion de subproductos 
    busqueda= st.text_input("Escriba el grupo de productos de su interés", type = "search", key = "producto_selec")
    if busqueda != "": 
        df_filtrado= df_filtrado[df_filtrado["grupo"].fillna("").str.contains(busqueda, case = False, na= False)]
        if df_filtrado.empty: 
            st.warning("No coincide ningún registro con la busqueda")
            st.stop()
st.dataframe(df_filtrado) 

agrupacion = df_filtrado.groupby(["region", "ciudad"])["costo_usd"].sum().reset_index().rename(columns = {"ciudad": "ciudad", "region": "region", "costo_usd": "totales_ciudad"}).sort_values(by= "totales_ciudad", ascending = False )
mas_cara = agrupacion.iloc[0]
ciudad_mas_cara = mas_cara["ciudad"]
costo_mas_cara = mas_cara["totales_ciudad"]
mas_accesible = agrupacion.iloc[-1]
ciudad_mas_accesible = mas_accesible["ciudad"]
costo_mas_accesible = mas_accesible["totales_ciudad"]
costo_ref = agrupacion["totales_ciudad"].mean()
brecha = ingreso_mensual- costo_ref 
cobertura = ingreso_mensual / costo_ref 


col1, col2, col3, col4 = st.columns(4)

with col1: 
    st.metric (label="**Canasta promedio**",
        value=f"${costo_ref:,.2f}"
    )
#costo_ref: promedio de totales_ciudad["costo_usd"].
with col2: 
    st.metric(label= "**Saldo vs. tu ingreso**", 
              value = f"${brecha:,.2f}",
              delta=f"{cobertura * 100:.1f}% cobertura" 
              )
#cobertura = ingreso / costo_ref.
with col3: 
    
    st.metric(label = "**Ciudad más cara:**", 
              value = ciudad_mas_cara,
              delta=f"${costo_mas_cara:,.2f}", 
              delta_color="inverse"
              )

with col4: 
    st.metric(
        label="**Más accesible**",
        value=ciudad_mas_accesible,
        delta=f"${costo_mas_accesible:,.2f}"
    )
    
st.progress(min(cobertura, 1.0), text= f"Cobertura del ingreso: {cobertura * 100:.1f}%", width="stretch")
        
if brecha < 0: 
    st.error(f"Déficit: Te faltan ${abs(brecha):,.2f} para cubrir la canasta promedio.")
elif(cobertura < 1.15): 
    st.warning(f"Presupuesto ajustado: Cubres la canasta, pero tu margen de ahorro es menor al 15% (${brecha:,.2f}).")
else: 
    st.success(f"Presupuesto holgado: Cubres la canasta con un excedente de ${brecha:,.2f}.")



    

