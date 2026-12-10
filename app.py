import json
import random
import re
import streamlit as st
from groq import Groq

# ==============================================================
# 1. CONFIGURACIÓN DE PÁGINA
# ==============================================================
st.set_page_config(
    page_title="Alquimia Lírica Pro | Modular Studio",
    page_icon="🎵",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ==============================================================
# 2. BANCO DE HISTORIAS HUMANAS COTIDIANAS (SEMILLAS ANCLA)
# ==============================================================
IDEAS_COTIDIANAS = [
    ("Descubrí que me mentías al revisar fotos viejas donde ya mirabas a otra persona.", 75),
    ("El silencio incómodo en el auto cuando ambos sabemos que esto ya se terminó.", 50),
    ("Te perdono no porque lo merezcas, sino porque mi paz mental no es negociable.", 350),
    ("La ansiedad de ver tu nombre en 'en línea' sabiendo que ya no es a mí a quien le escribes.", 100),
    ("Fui yo quien arruinó la relación por miedo a que descubrieras quién soy de verdad.", 30),
    ("Tiradera elegante: tu traición no me destruyó, me volvió exitoso e inalcanzable.", 150),
    ("Verte en brazos de otro y tragarme las ganas de gritar en medio de la fiesta.", 125),
    ("Toqué fondo en el piso de mi cuarto y entendí que nadie vendría a salvarme excepto yo.", 200),
    ("La culpa de haber sido quien empacó las maletas sin darte una última explicación.", 30),
    ("Un amor cotidiano y sano: bailar descalzos en la cocina mientras se calienta el café.", 500),
    ("Borrar tu número de memoria para no llamarte ebrio a las tres de la mañana.", 125),
    ("La felicidad explosiva de caminar por la calle sabiendo que por fin dejé de extrañarte.", 540),
    ("La calma absoluta de mirar la lluvia sabiendo que las heridas ya cerraron.", 600),
    ("Estar rodeado de gente en una discoteca y sentirme en el vacío más absoluto.", 50),
    ("Agradecerte el tiempo juntos, desearte lo mejor y cerrar la puerta con una sonrisa.", 350),
]

# ==============================================================
# 3. MAPA DE CONCIENCIA DE HAWKINS (EMOCIÓN Y VIRALIDAD)
# ==============================================================
HAWKINS_SCALE = {
    20: {"nombre": "Vergüenza (20)", "emocion": "Humillación / Desprecio", "viralidad": "84%", "color": "#7f1d1d", "psicologia": "Vulnerabilidad extrema, confesar lo innombrable."},
    30: {"nombre": "Culpa (30)", "emocion": "Remordimiento / Castigo", "viralidad": "89%", "color": "#991b1b", "psicologia": "Baladas desgarradoras de arrepentimiento y deudas morales."},
    50: {"nombre": "Apatía (50)", "emocion": "Desesperanza / Indiferencia", "viralidad": "80%", "color": "#9a3412", "psicologia": "Nihilismo urbano, canciones 'sad', vacío existencial compartido."},
    75: {"nombre": "Pena / Duelo (75)", "emocion": "Tristeza / Pérdida", "viralidad": "94%", "color": "#c2410c", "psicologia": "Duelo universal, despedidas inevitables (Efecto Adele)."},
    100: {"nombre": "Miedo (100)", "emocion": "Ansiedad / Amenaza", "viralidad": "91%", "color": "#b45309", "psicologia": "Paranoia, terror al abandono, la zozobra de quedarse solo."},
    125: {"nombre": "Deseo / Apego (125)", "emocion": "Lujuria / Obsesión", "viralidad": "97%", "color": "#a16207", "psicologia": "Amor tóxico, sensualidad insaciable, adicción (Trap / Urbano)."},
    150: {"nombre": "Ira / Rabia (150)", "emocion": "Resentimiento / Venganza", "viralidad": "99%", "color": "#dc2626", "psicologia": "Tiraderas viscerales, despecho furioso, cobrar traiciones."},
    175: {"nombre": "Orgullo (175)", "emocion": "Superioridad / Egolatría", "viralidad": "95%", "color": "#e11d48", "psicologia": "Flexing, presumir logros, 'nadie creía en mí' (Hip Hop)."},
    200: {"nombre": "Coraje (200) [Umbral]", "emocion": "Valentía / Determinación", "viralidad": "93%", "color": "#16a34a", "psicologia": "Himnos de superación personal, levantarse tras la caída."},
    250: {"nombre": "Neutralidad (250)", "emocion": "Confianza / Desapego", "viralidad": "82%", "color": "#0d9488", "psicologia": "Cero drama, fluir con la vida, madurez despreocupada."},
    310: {"nombre": "Voluntad (310)", "emocion": "Optimismo / Enfoque", "viralidad": "88%", "color": "#0284c7", "psicologia": "Mentalidad imparable, disciplina de hierro, fe en el proceso."},
    350: {"nombre": "Aceptación (350)", "emocion": "Perdón / Trascendencia", "viralidad": "92%", "color": "#2563eb", "psicologia": "Cierre de ciclos en paz, soltar rencores, reconciliación íntima."},
    400: {"nombre": "Razón / Sabiduría (400)", "emocion": "Claridad / Discernimiento", "viralidad": "85%", "color": "#4f46e5", "psicologia": "Rap consciente, metáforas reflexivas, análisis psicológico."},
    500: {"nombre": "Amor Incondicional (500)", "emocion": "Compasión / Reverencia", "viralidad": "96%", "color": "#7c3aed", "psicologia": "Himnos atemporales de amor que erizan la piel (Coldplay)."},
    540: {"nombre": "Alegría Serena (540)", "emocion": "Éxtasis / Celebración", "viralidad": "97%", "color": "#c026d3", "psicologia": "Euforia de vivir, fiesta contagiosa, liberación pura."},
    600: {"nombre": "Paz / Unidad (600)", "emocion": "Serenidad / Trascendencia", "viralidad": "78%", "color": "#059669", "psicologia": "Trascendencia, silencio sonoro y trance pacífico."}
}

# ==============================================================
# 4. GESTIÓN DE SESIÓN Y MEMORIA PERSISTENTE
# ==============================================================
ESTADOS_INICIALES = {
    "texto_input": "",
    "historia_base": "",
    "slider_hawkins": 500,
    "analisis_hawkins": None,
    "secciones_cancion": None,  # Diccionario modular
    "letra_ingles_adaptada": None,
    "guia_produccion": None
}
for key, val in ESTADOS_INICIALES.items():
    if key not in st.session_state:
        st.session_state[key] = val

api_key_default = ""
try:
    if "GROQ_API_KEY" in st.secrets:
        api_key_default = st.secrets["GROQ_API_KEY"].strip()
except Exception:
    pass

# ==============================================================
# 5. MOTOR GROQ OPTIMIZADO
# ==============================================================
def get_groq_client(api_key: str):
    return Groq(api_key=api_key.strip())

def resolver_modelos_groq(client):
    try:
        todos = [m.id for m in client.models.list().data]
        chat_models = [
            m for m in todos 
            if not any(x in m.lower() for x in ["whisper", "guard", "audio", "orpheus", "embed", "tts", "stt", "vision", "safeguard"])
        ]
        preferentes = [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3.8-27b",
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant"
        ]
        disponibles = [p for p in preferentes if p in chat_models]
        if disponibles:
            return disponibles
        elif chat_models:
            return chat_models
    except Exception:
        pass
    return ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]

def llamar_groq_dinamico(client, mensajes, temperature=0.6, json_mode=False):
    modelos = resolver_modelos_groq(client)
    ultimo_err = None

    for mod in modelos:
        kwargs = {
            "model": mod,
            "messages": mensajes,
            "temperature": temperature,
            "max_tokens": 4096,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        if any(r in mod.lower() for r in ["gpt-oss", "qwen3.8"]):
            kwargs["reasoning_format"] = "hidden"

        try:
            res = client.chat.completions.create(**kwargs)
            msg = res.choices[0].message
            contenido = getattr(msg, 'content', None) or getattr(msg, 'reasoning', None) or ""
            if contenido:
                return contenido, mod
        except Exception:
            try:
                kwargs.pop("reasoning_format", None)
                res = client.chat.completions.create(**kwargs)
                msg = res.choices[0].message
                contenido = getattr(msg, 'content', None) or getattr(msg, 'reasoning', None) or ""
                if contenido:
                    return contenido, mod
            except Exception as e2:
                ultimo_err = e2
                continue

    raise Exception(f"Falla con los modelos disponibles ({modelos}): {ultimo_err}")

# ==============================================================
# 6. MODULADOR HAWKINS EN VIVO
# ==============================================================
def transmutar_semilla_rapida(texto_base: str, frecuencia_num: int, api_key: str) -> str:
    if not api_key.strip() or not texto_base.strip():
        return texto_base
    try:
        client = get_groq_client(api_key)
        frec_info = HAWKINS_SCALE.get(frecuencia_num, HAWKINS_SCALE[500])
        prompt = f"""Reescribe esta premisa para reflejar de forma directa y emocional la frecuencia de {frec_info['nombre']} (Emoción: {frec_info['emocion']}).
Conserva la situación y personajes, pero adapta la actitud y sentimiento al nivel indicado.
Responde ÚNICAMENTE con la frase reescrita en 1 o 2 oraciones cotidianas y directas, sin comillas ni explicaciones adicionales.

PREMISA BASE:
"{texto_base}" """

        res, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.4)
        limpio = re.sub(r'<think>.*?</think>', '', res, flags=re.DOTALL).strip()
        return limpio.replace('"', '').replace('\n', ' ')
    except Exception:
        return texto_base

# ==============================================================
# 7. PARSER MODULAR DE SECCIONES
# ==============================================================
def parsear_cancion_a_secciones(texto_cancion: str) -> dict:
    """Divide la canción generada en un diccionario modular con claves estructuradas"""
    limpio = re.sub(r'<think>.*?</think>', '', texto_cancion, flags=re.DOTALL).strip()
    
    patrones = {
        "verse_1": r'\[Verse 1\](.*?)(?=\[(?:Pre-Chorus|Chorus)\]|\Z)',
        "pre_chorus": r'\[Pre-Chorus\](.*?)(?=\[Chorus\]|\Z)',
        "chorus": r'\[Chorus\](.*?)(?=\[(?:Post-Chorus|Verse 2|Bridge)\]|\Z)',
        "post_chorus": r'\[Post-Chorus\](.*?)(?=\[Verse 2\]|\Z)',
        "verse_2": r'\[Verse 2\](.*?)(?=\[(?:Pre-Chorus|Chorus|Bridge)\]|\Z)',
        "bridge": r'\[Bridge\](.*?)(?=\[(?:Chorus Final|Chorus)\]|\Z)',
        "chorus_final": r'\[(?:Chorus Final|Chorus 3)\](.*?)(?=\[Outro\]|\Z)',
        "outro": r'\[Outro\](.*?)(?=\Z)'
    }
    
    secciones = {}
    for clave, pat in patrones.items():
        match = re.search(pat, limpio, re.DOTALL | re.IGNORECASE)
        if match:
            secciones[clave] = match.group(1).strip()
        else:
            secciones[clave] = ""
            
    # Salvaguardas en caso de que alguna etiqueta difiera
    if not secciones["chorus_final"] and secciones["chorus"]:
        secciones["chorus_final"] = secciones["chorus"]
    if not secciones["verse_1"] and len(limpio) > 30:
        secciones["verse_1"] = limpio[:200]
        
    return secciones

def compilar_cancion_completa(secciones: dict) -> str:
    """Ensambla todos los bloques modulares respetando los enlaces de Pre-Coro y Coro"""
    return f"""[Verse 1]
{secciones.get('verse_1', '')}

[Pre-Chorus]
{secciones.get('pre_chorus', '')}

[Chorus]
{secciones.get('chorus', '')}

[Post-Chorus]
{secciones.get('post_chorus', '')}

[Verse 2]
{secciones.get('verse_2', '')}

[Pre-Chorus]
{secciones.get('pre_chorus', '')}

[Chorus]
{secciones.get('chorus', '')}

[Bridge]
{secciones.get('bridge', '')}

[Chorus Final]
{secciones.get('chorus_final', '')}

[Outro]
{secciones.get('outro', '')}""".strip()

# ==============================================================
# 8. MOTOR QUIRÚRGICO DE REGENERACIÓN POR CAJÓN
# ==============================================================
def regenerar_seccion_especifica(
    clave_seccion: str,
    intencion: str,
    cancion_actual: dict,
    frec_num: int,
    modo_estilo: str,
    rima_esquema: str,
    rango_silabas: tuple,
    api_key: str
) -> str:
    """Reescribe únicamente un cajón garantizando coherencia con el resto de la historia"""
    client = get_groq_client(api_key)
    frec_info = HAWKINS_SCALE.get(frec_num, HAWKINS_SCALE[500])
    min_sil, max_sil = rango_silabas
    cancion_texto_completo = compilar_cancion_completa(cancion_actual)
    texto_actual_seccion = cancion_actual.get(clave_seccion, "")

    nombres_seccion = {
        "verse_1": "Verso 1 (Plantea la escena)",
        "pre_chorus": "Pre-Coro (Tensión anticipatoria que se repite)",
        "chorus": "Coro (El gancho central que se repite en toda la canción)",
        "post_chorus": "Post-Coro (Gancho rítmico de 2 líneas)",
        "verse_2": "Verso 2 (Evolución de la narrativa)",
        "bridge": "Puente / Bridge (Quiebre armónico y emocional)",
        "chorus_final": "Coro Final (Clímax catártico con ad-libs)",
        "outro": "Outro (Desvanecimiento o cierre)"
    }
    nombre_legible = nombres_seccion.get(clave_seccion, clave_seccion)
    limite_lineas = "EXACTAMENTE 2 LÍNEAS" if clave_seccion == "post_chorus" else "MÁXIMO 4 LÍNEAS"

    if intencion == "potenciar":
        directriz_intencion = "Dale mucho más PUNCH, gancho comercial, metáforas afiladas y frases contundentes que queden grabadas en la mente."
    elif intencion == "emotivo":
        directriz_intencion = f"Eleva al máximo la VULNERABILIDAD y la emoción psicológica hacia {frec_info['nombre']} ({frec_info['emocion']}). Que erice la piel."
    else: # alternativa
        directriz_intencion = "Genera una propuesta completamente FRESCA y DIFERENTE pero coherente con el argumento de la canción."

    prompt = f"""Eres un letrista y productor discográfico de élite.

CANCIÓN ACTUAL COMPLETA (CONTEXTO DE LA HISTORIA):
\"\"\"
{cancion_texto_completo}
\"\"\"

SECCIÓN A REESCRIBIR: {nombre_legible}
TEXTO ACTUAL DE ESTA SECCIÓN:
\"\"\"{texto_actual_seccion}\"\"\"

MISIÓN:
Reescribe EXCLUSIVAMENTE esta sección con este objetivo:
{directriz_intencion}

REGLAS ESTRICTAS E INQUEBRANTABLES:
1. LONGITUD: {limite_lineas}. Prohibido escribir versos de más.
2. MÉTRICA: Cada verso debe tener entre {min_sil} y {max_sil} sílabas métricas reales (isosilabismo).
3. RIMA: Esquema {rima_esquema}. PROHIBIDA la rima idéntica o muletillas al final de las líneas.
4. ESTILO: {modo_estilo}.
5. SALIDA: Devuelve ÚNICAMENTE los versos de la sección reescrita, sin títulos, sin corchetes, sin introducciones ni comillas.

Entrega directamente los versos:"""

    salida, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.6)
    limpio = re.sub(r'<think>.*?</think>', '', salida, flags=re.DOTALL).strip()
    return limpio.replace('"', '')

# ==============================================================
# 9. ADAPTACIÓN AL INGLÉS & SUNO (A DEMANDA)
# ==============================================================
def adaptar_cancion_al_ingles_y_produccion(
    secciones_es: dict,
    frec_num: int,
    genero_ritmo: str,
    rima_esquema: str,
    rango_silabas: tuple,
    api_key: str
):
    client = get_groq_client(api_key)
    frec_info = HAWKINS_SCALE.get(frec_num, HAWKINS_SCALE[500])
    cancion_es = compilar_cancion_completa(secciones_es)
    min_sil, max_sil = rango_silabas

    prompt = f"""You are a master English lyricist and music producer.
Here is the finalized Spanish song lyrics:
\"\"\"
{cancion_es}
\"\"\"

TASKS:
1. Create a radio-ready ENGLISH TRANS-ADAPTATION (not literal; rhymed, matching the syllable cadence of {min_sil}-{max_sil} syllables, scheme {rima_esquema}).
2. Create PRODUCTION METATAGS for Suno AI / Udio (Style prompt, BPM, Key, vocal direction).

FORMAT REQUIREMENT:
===INGLES===
[Full English lyrics with section tags]
===PRODUCCION===
[BPM, Key, Suno/Udio Style Prompt, Vocal notes]"""

    salida, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.5)
    limpio = re.sub(r'<think>.*?</think>', '', salida, flags=re.DOTALL).strip()

    patron_en = re.search(r'===\s*INGL[EÉ]S\s*===\s*(.*?)(?====\s*PRODUCCI[OÓ]N\s*===|\Z)', limpio, re.DOTALL | re.IGNORECASE)
    patron_prod = re.search(r'===\s*PRODUCCI[OÓ]N\s*===\s*(.*)', limpio, re.DOTALL | re.IGNORECASE)

    en_txt = patron_en.group(1).strip() if patron_en else limpio
    prod_txt = patron_prod.group(1).strip() if patron_prod else f"Style: {genero_ritmo} | Hawkins: {frec_info['nombre']}"
    return en_txt, prod_txt

# ==============================================================
# 10. BARRA LATERAL
# ==============================================================
with st.sidebar:
    st.header("⚙️ Configuración")
    
    groq_api_key_input = st.text_input(
        "Groq API Key:",
        value=api_key_default,
        type="password",
        placeholder="gsk_..."
    )
    api_key_activa = groq_api_key_input.strip() or api_key_default

    if api_key_activa:
        st.success("🟢 API Key activa")
    else:
        st.warning("Pega tu clave gratis de console.groq.com")

    st.markdown("---")
    st.markdown("### 📘 Taller Modular de Canciones")
    st.caption(
        "Cada cajón cuenta con botones para potenciar o hacer más emotiva esa sección específica. "
        "Las modificaciones al Coro o Pre-Coro se sincronizan automáticamente en toda la obra."
    )

    if st.button("🗑️ Limpiar todo el taller"):
        for k, v in ESTADOS_INICIALES.items():
            st.session_state[k] = v
        st.rerun()

# ==============================================================
# 11. PANEL PRINCIPAL: LIENZO DE CREACIÓN
# ==============================================================
st.title("🎵 Alquimia Lírica Pro")
st.caption("Estudio Modular de Composición, Resonancia Hawkins y Métrica Silábica")

col_top_a, col_top_b = st.columns([2, 1])
with col_top_a:
    st.markdown("#### ✍️ Semilla de Inspiración")
with col_top_b:
    if st.button("🎲 Sorpréndeme con una Idea"):
        idea_sel, frec_sel = random.choice(IDEAS_COTIDIANAS)
        st.session_state["historia_base"] = idea_sel
        st.session_state["slider_hawkins"] = frec_sel
        if api_key_activa:
            with st.spinner("Creando semilla emocional..."):
                frase_mutada = transmutar_semilla_rapida(idea_sel, frec_sel, api_key_activa)
                st.session_state["texto_input"] = frase_mutada
        else:
            st.session_state["texto_input"] = idea_sel
        st.rerun()

texto_actual = st.text_area(
    "Escribe tu idea/historia o pega versos para componer:",
    value=st.session_state["texto_input"],
    height=110,
    placeholder="Ej: Empaqué mis cosas y salí sin decir nada... o describe tu conflicto aquí..."
)
st.session_state["texto_input"] = texto_actual
if texto_actual.strip() and not st.session_state["historia_base"]:
    st.session_state["historia_base"] = texto_actual.strip()

# CONTROLES ARTÍSTICOS
st.markdown("##### 🎛️ Dirección Artística & Métrica")
col_estilo, col_pov, col_rima = st.columns(3)

with col_estilo:
    modo_estilo_sel = st.selectbox(
        "Estilo Lírico:",
        options=["Simple (Cotidiano / Pop Directo)", "Descriptivo (Poético / Cinematográfico)"],
        index=0
    )

with col_pov:
    narrativa_pov_sel = st.selectbox(
        "Perspectiva (POV):",
        options=[
            "1ª Persona ('Yo' - Íntimo / Confesional)",
            "2ª Persona ('Tú' - Confrontación / Carta abierta)",
            "3ª Persona ('Él / Ella' - Crónica / Testigo)",
            "Mixto / Diálogo ('Tú y Yo' - Conversacional)",
            "Omnisciente ('Voz Universal' - Filosófico)"
        ],
        index=0
    )

with col_rima:
    rima_sel = st.selectbox(
        "Esquema de Rima:",
        options=["ABAB (Alterna pop / Dinámica)", "AABB (Pareado clásico)", "ABCB (Balada tradicional)", "AAAA (Monorrima contundente)"],
        index=0
    )

col_silabas, col_ritmo = st.columns([1, 1])

with col_silabas:
    rango_silabas_sel = st.slider(
        "📏 Métrica por verso (Rango de sílabas):",
        min_value=5,
        max_value=16,
        value=(7, 12),
        step=1,
        help="Garantiza que todas las líneas se mantengan en este rango de sílabas para una cuadratura musical precisa."
    )

with col_ritmo:
    genero_sel = st.selectbox(
        "Género / Cadencia:",
        options=[
            "Pop Urbano / Reggaetón Comercial",
            "Balada Acústica / Pop Emocional",
            "Indie Rock / Pop Alternativo",
            "Trap / Hip Hop Consciente",
            "R&B Contemporáneo / Soul",
            "Corrido Tumbado / Regional"
        ],
        index=0
    )

# SLIDER HAWKINS MODULADOR
st.markdown("---")
st.markdown("##### 🎚️ Nivel de Resonancia Hawkins (Modulador de Emoción)")

frec_seleccionada = st.select_slider(
    "Mueve el slider para modular la emoción en tiempo real:",
    options=list(HAWKINS_SCALE.keys()),
    value=st.session_state["slider_hawkins"],
    format_func=lambda x: HAWKINS_SCALE[x]["nombre"]
)

if frec_seleccionada != st.session_state["slider_hawkins"]:
    st.session_state["slider_hawkins"] = frec_seleccionada
    base = st.session_state["historia_base"].strip() or st.session_state["texto_input"].strip()
    if base and api_key_activa:
        with st.spinner("Modulando emoción de la historia..."):
            frase_adaptada = transmutar_semilla_rapida(base, frec_seleccionada, api_key_activa)
            st.session_state["texto_input"] = frase_adaptada
            st.rerun()

info_frec = HAWKINS_SCALE[frec_seleccionada]

st.markdown(
    f"""<div style="background-color: #0b1120; border-left: 6px solid {info_frec['color']}; padding: 10px 14px; border-radius: 8px; margin-bottom: 12px;">
<span style="color: #ffffff; font-weight: bold; font-size: 15px;">{info_frec['nombre']}</span> — 
<span style="color: #38bdf8; font-size: 13px;">Viralidad: {info_frec['viralidad']} | {info_frec['emocion']}</span>
</div>""",
    unsafe_allow_html=True
)

# BOTÓN MAESTRO DE COMPOSICIÓN INICIAL
if st.button("✨ Componer Canción Completa (Desglose Modular)", type="primary", use_container_width=True):
    texto_base = st.session_state["texto_input"].strip()
    if not api_key_activa:
        st.error("⚠️ Falta la Groq API Key en la barra lateral.")
    elif not texto_base:
        st.warning("Ingresa una idea en el cajón superior.")
    else:
        with st.spinner("Componiendo arquitectura de la canción en bloques modulares..."):
            try:
                client = get_groq_client(api_key_activa)
                min_sil, max_sil = rango_silabas_sel
                prompt = f"""Eres un galardonado compositor musical y letrista pop.
Compón una canción completa con estructura Hitmaker Pop basada en:
- IDEA: "{texto_base}"
- HAWKINS: {info_frec['nombre']} ({info_frec['emocion']}).
- GÉNERO: {genero_sel} | POV: {narrativa_pov_sel} | RIMA: {rima_sel}.
- MÉTRICA: Cada verso debe tener rigurosamente entre {min_sil} y {max_sil} sílabas métricas.
- REGLA DE LÍNEAS:
  [Verse 1]: Máximo 4 líneas.
  [Pre-Chorus]: De 2 a 4 líneas.
  [Chorus]: Máximo 4 líneas (gancho principal memorable).
  [Post-Chorus]: EXACTAMENTE 2 LÍNEAS (gancho rítmico con ad-libs).
  [Verse 2]: Máximo 4 líneas (evolución de la historia).
  [Bridge]: Máximo 4 líneas (quiebre emocional).
  [Chorus Final]: Máximo 4 líneas (clímax explosivo).
  [Outro]: De 2 a 4 líneas.

PROHIBIDA LA RIMA IDÉNTICA O REPETIR LA MISMA PALABRA AL FINAL DE LOS VERSOS.

Entrega la canción estructurada con las etiquetas exactas [Verse 1], [Pre-Chorus], [Chorus], [Post-Chorus], [Verse 2], [Bridge], [Chorus Final], [Outro]."""

                salida_cruda, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.6)
                st.session_state["secciones_cancion"] = parsear_cancion_a_secciones(salida_cruda)
                st.session_state["letra_ingles_adaptada"] = None
                st.session_state["guia_produccion"] = None
                st.rerun()
            except Exception as e:
                st.error(f"Error al componer: {e}")

# ==============================================================
# 12. ESTUDIO MODULAR DE CAJONES INTERACTIVOS (OPCIÓN A)
# ==============================================================
if st.session_state.get("secciones_cancion"):
    secs = st.session_state["secciones_cancion"]

    st.markdown("---")
    st.markdown("### 🎛️ Estudio Modular de Canción")
    st.caption("Modifica o potencia cualquier sección de forma independiente. Las modificaciones en Coro y Pre-Coro se replican en toda la canción.")

    def render_cajon_seccion(clave: str, titulo: str, subtitulo: str, es_compartido: bool = False):
        st.markdown(
            f"""<div style="background-color: #0f172a; padding: 10px 14px; border-radius: 8px 8px 0 0; border-left: 4px solid {'#38bdf8' if es_compartido else '#10b981'}; margin-top: 14px;">
<b>{titulo}</b> <span style="font-size: 12px; color: #94a3b8;">({subtitulo})</span>
{'<span style="background-color: #0284c7; color: white; padding: 1px 6px; border-radius: 6px; font-size: 11px; margin-left: 6px;">Vinculado</span>' if es_compartido else ''}
</div>""",
            unsafe_allow_html=True
        )

        # Editor de texto para edición manual directa
        nuevo_texto = st.text_area(
            f"Contenido de {titulo}",
            value=secs.get(clave, ""),
            height=95,
            label_visibility="collapsed",
            key=f"txt_{clave}"
        )
        if nuevo_texto != secs.get(clave, ""):
            st.session_state["secciones_cancion"][clave] = nuevo_texto

        # Botones quirúrgicos de acción
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("⚡ Potenciar", key=f"btn_pot_{clave}", use_container_width=True, help="Más gancho, punch e impacto comercial"):
                with st.spinner(f"Potenciando {titulo}..."):
                    res = regenerar_seccion_especifica(
                        clave_seccion=clave,
                        intencion="potenciar",
                        cancion_actual=st.session_state["secciones_cancion"],
                        frec_num=frec_seleccionada,
                        modo_estilo=modo_estilo_sel,
                        rima_esquema=rima_sel,
                        rango_silabas=rango_silabas_sel,
                        api_key=api_key_activa
                    )
                    st.session_state["secciones_cancion"][clave] = res
                    st.rerun()
        with c2:
            if st.button("💔 Más Emotivo", key=f"btn_emo_{clave}", use_container_width=True, help="Mayor vulnerabilidad y desahogo según Hawkins"):
                with st.spinner(f"Profundizando emoción en {titulo}..."):
                    res = regenerar_seccion_especifica(
                        clave_seccion=clave,
                        intencion="emotivo",
                        cancion_actual=st.session_state["secciones_cancion"],
                        frec_num=frec_seleccionada,
                        modo_estilo=modo_estilo_sel,
                        rima_esquema=rima_sel,
                        rango_silabas=rango_silabas_sel,
                        api_key=api_key_activa
                    )
                    st.session_state["secciones_cancion"][clave] = res
                    st.rerun()
        with c3:
            if st.button("🔄 Alternativa", key=f"btn_alt_{clave}", use_container_width=True, help="Otra propuesta fresca con la misma rima y métrica"):
                with st.spinner(f"Generando alternativa para {titulo}..."):
                    res = regenerar_seccion_especifica(
                        clave_seccion=clave,
                        intencion="alternativa",
                        cancion_actual=st.session_state["secciones_cancion"],
                        frec_num=frec_seleccionada,
                        modo_estilo=modo_estilo_sel,
                        rima_esquema=rima_sel,
                        rango_silabas=rango_silabas_sel,
                        api_key=api_key_activa
                    )
                    st.session_state["secciones_cancion"][clave] = res
                    st.rerun()

    # RENDERIZADO DE LOS 8 CAJONES
    render_cajon_seccion("verse_1", "🎙️ [Verse 1]", "Máx 4 líneas • Plantea escena y conflicto", es_compartido=False)
    render_cajon_seccion("pre_chorus", "⏳ [Pre-Chorus]", "2 a 4 líneas • Tensión compartida antes del coro", es_compartido=True)
    render_cajon_seccion("chorus", "💥 [Chorus]", "Máx 4 líneas • Gancho central repetido en toda la canción", es_compartido=True)
    render_cajon_seccion("post_chorus", "🪩 [Post-Chorus]", "Exactamente 2 líneas • Gancho rítmico bailable", es_compartido=True)
    render_cajon_seccion("verse_2", "📖 [Verse 2]", "Máx 4 líneas • Evolución lírica de la historia", es_compartido=False)
    render_cajon_seccion("bridge", "⚡ [Bridge / Puente]", "Máx 4 líneas • Quiebre musical y máxima catarsis", es_compartido=False)
    render_cajon_seccion("chorus_final", "🔥 [Chorus Final]", "Máx 4 líneas • Clímax explosivo e independiente", es_compartido=False)
    render_cajon_seccion("outro", "🚪 [Outro]", "2 a 4 líneas • Cierre o fade-out", es_compartido=False)

    # VISTA PREVIA Y CONSOLIDACIÓN MAESTRA
    st.markdown("---")
    st.markdown("#### 🎼 Canción Completa Ensamblada (Español)")
    cancion_final_es = compilar_cancion_completa(st.session_state["secciones_cancion"])
    st.code(cancion_final_es, language="markdown")

    # BOTÓN PARA GENERAR VERSIÓN EN INGLÉS Y SUNO (OPCIÓN A)
    st.markdown(" ")
    if st.button("🇺🇸 Adaptar Canción Definitiva al Inglés & Guía Suno/Udio", type="secondary", use_container_width=True):
        if not api_key_activa:
            st.error("⚠️ Ingresa tu Groq API Key en la barra lateral.")
        else:
            with st.spinner("Creando adaptación cantable al inglés y metatags de producción..."):
                try:
                    en_txt, prod_txt = adaptar_cancion_al_ingles_y_produccion(
                        secciones_es=st.session_state["secciones_cancion"],
                        frec_num=frec_seleccionada,
                        genero_ritmo=genero_sel,
                        rima_esquema=rima_sel,
                        rango_silabas=rango_silabas_sel,
                        api_key=api_key_activa
                    )
                    st.session_state["letra_ingles_adaptada"] = en_txt
                    st.session_state["guia_produccion"] = prod_txt
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al adaptar al inglés: {e}")

    # RESULTADOS EN INGLÉS Y PRODUCCIÓN
    if st.session_state.get("letra_ingles_adaptada"):
        tab_en, tab_prod = st.tabs(["🇺🇸 Versión en Inglés (Rhymed & Singable)", "🎛️ Guía de Producción & Metatags"])
        with tab_en:
            st.code(st.session_state["letra_ingles_adaptada"], language="markdown")
        with tab_prod:
            st.code(st.session_state["guia_produccion"], language="yaml")
