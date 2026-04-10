import streamlit as st
import google.genai as genai
from google.genai import types
from PIL import Image
from streamlit_paste_button import paste_image_button
import io

# 1. CONFIGURACIÓN
API_KEY = "AIzaSyAWYLg68A-tyQz_RrgrwYE6hKDsmRLKKNo"
client = genai.Client(api_key=API_KEY, http_options=types.HttpOptions(api_version="v1"))
MODELO = "gemini-1.5-flash-latest"

st.set_page_config(page_title="ArbitraBot-IA Pro", page_icon="📈", layout="wide")
st.title("🚀 ArbitraBot-IA Pro: Multi-Plataforma")

if 'shared_data' not in st.session_state:
    st.session_state.shared_data = None

# --- PASO 1: OBTENCIÓN DE DATOS ---
st.markdown("## Paso 1: Obtener Datos del Producto")
main_tab_manual, main_tab_ia = st.tabs(["🛠️ Versión Manual", "🤖 Versión IA"])

with main_tab_manual:
    col_man1, col_man2 = st.columns(2)
    with col_man1:
        st.subheader("Datos de la Oferta")
        nombre_prod_man = st.text_input("Nombre del producto", placeholder="Ej: Romans E-Z Hang", key="man_name")
        talla_man = st.text_input("Talla o variante", placeholder="Ej: 32 oz / Mediana", key="man_variant")
        
    with col_man2:
        st.subheader("Validación de Precios")
        # --- EL BOTÓN MEJORADO ---
        if nombre_prod_man:
            # Query genérica para detectar Amazon, ML o cualquier tienda
            query_grounding = f"{nombre_prod_man} precio mexico amazon mercado libre"
            google_url = f"https://www.google.com/search?q={query_grounding.replace(' ', '+')}"
            st.link_button("🌐 Verificar Precio en Google (Amazon/ML)", google_url)
            st.caption("Google te mostrará el precio más bajo entre Amazon y Mercado Libre.")

        precio_ref_man = st.number_input("Precio de Referencia (Tienda $)", min_value=0.0, step=1.0, key="man_amazon")
        precio_grupo_man = st.number_input("Tu Costo (Grupo $)", min_value=0.0, step=1.0, key="man_cost")

    if st.button("🛠️ Generar Publicación", type="primary"):
        if nombre_prod_man and precio_ref_man > 0 and precio_grupo_man > 0:
            st.session_state.shared_data = {
                'prod': nombre_prod_man,
                'ref': precio_ref_man,
                'cost': precio_grupo_man,
                'variant': talla_man if talla_man else 'N/A'
            }
            st.success("✅ Datos listos.")

with main_tab_ia:
    st.info("🤖 El análisis de IA ahora también busca referencias generales en la web.")
    col_ia1, col_ia2 = st.columns(2)
    with col_ia1:
        archivo_ia = st.file_uploader("Subir imagen", type=["jpg", "png", "jpeg"], key="ia_file")
        pasted_img_ia = paste_image_button("📋 PEGAR Screenshot", key="ia_paste")
        img_final_ia = Image.open(archivo_ia) if archivo_ia else (pasted_img_ia.image_data if pasted_img_ia and pasted_img_ia.image_data else None)
        if img_final_ia: st.image(img_final_ia, width=400)
    with col_ia2:
        precio_grupo_ia = st.number_input("Tu Costo (Grupo $)", min_value=0.0, step=1.0, key="ia_cost")
    
    if st.button("🤖 Analizar con IA"):
        if img_final_ia and precio_grupo_ia > 0:
            with st.spinner("IA analizando..."):
                try:
                    prompt_ia = "Extract: Product Name, Best Market Price in Mexico. Format: PRODUCT: [name] | PRICE: [price] | ERROR: N/A"
                    response_ia = client.models.generate_content(model=MODELO, contents=[prompt_ia, img_final_ia])
                    resp = response_ia.text.strip().split('|')
                    if len(resp) >= 2:
                        st.session_state.shared_data = {
                            'prod': resp[0].replace('PRODUCT:', '').strip(),
                            'ref': float(resp[1].replace('PRICE:', '').strip()),
                            'cost': precio_grupo_ia,
                            'variant': 'Ver imagen'
                        }
                        st.success("🤖 IA completó el análisis.")
                except Exception as e: st.error(f"Error: {e}")

# --- PASO 2: RESULTADOS ---
if st.session_state.shared_data:
    data = st.session_state.shared_data
    ahorro_cliente = data['ref'] - data['cost']
    ganancia = ahorro_cliente * 0.40
    precio_venta = data['cost'] + ganancia
    
    st.divider()
    st.markdown("## Paso 2: Mensajes de Publicación")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("PRECIO DE VENTA", f"${precio_venta:.2f}")
    c2.metric("Tu Ganancia", f"${ganancia:.2f}")
    c3.metric("Ahorro Cliente", f"${ahorro_cliente:.2f}")

    t1, t2 = st.tabs(["🛒 Marketplace FB", "📱 Historias (WA/IG/FB)"])
    
    with t1:
        mp_desc = f"""⚠️ ¡OFERTA DE OPORTUNIDAD! ⚠️
*Producto:* {data['prod']}
*Estado:* Nuevo | *Variante:* {data['variant']}

❌ Precio en Tienda: ~${data['ref']:.2f}~
✅ *Precio Especial:* ${precio_venta:.2f}

💰 Ahorra más de *${ahorro_cliente - ganancia:.0f} pesos* vs tienda.
Entrega hoy en Hermosillo Sonora. ¡Mándame DM! 📲"""
        st.code(mp_desc, language="text")

    with t2:
        st_copy = f"""🔥 *¡SOLO HOY!* 🔥
🛍️ *{data['prod']}*

❌ En tienda: ~${data['ref']:.2f}~
💸 Aquí: *${precio_venta:.2f}*

💰 Ahorro de ${ahorro_cliente:.0f} pesos.
Entrega inmediata en Hermosillo 🚀📲"""
        st.code(st_copy, language="text")

st.markdown("---")
st.caption("ArbitraBot-IA Pro")