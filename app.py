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
    20: {"nombre": "Vergüenza (20)", "emocion": "Humillación / Desprecio", "viralidad": "84%", "color": "#7f1d1d", "psicologia": "Vulnerabilidad extrema, confesar lo oculto."},
    30: {"nombre": "Culpa (30)", "emocion": "Remordimiento / Castigo", "viralidad": "89%", "color": "#991b1b", "psicologia": "Baladas desgarradoras de arrepentimiento."},
    50: {"nombre": "Apatía (50)", "emocion": "Desesperanza / Indiferencia", "viralidad": "80%", "color": "#9a3412", "psicologia": "Canciones 'sad', vacío existencial compartido."},
    75: {"nombre": "Pena / Duelo (75)", "emocion": "Tristeza / Pérdida", "viralidad": "94%", "color": "#c2410c", "psicologia": "Duelo universal, despedidas inevitables (Adele)."},
    100: {"nombre": "Miedo (100)", "emocion": "Ansiedad / Amenaza", "viralidad": "91%", "color": "#b45309", "psicologia": "Paranoia, terror al abandono y a quedarse solo."},
    125: {"nombre": "Deseo / Apego (125)", "emocion": "Lujuria / Obsesión", "viralidad": "97%", "color": "#a16207", "psicologia": "Amor tóxico, sensualidad insaciable (Trap / Urbano)."},
    150: {"nombre": "Ira / Rabia (150)", "emocion": "Resentimiento / Venganza", "viralidad": "99%", "color": "#dc2626", "psicologia": "Tiraderas viscerales, despecho furioso (BZRP)."},
    175: {"nombre": "Orgullo (175)", "emocion": "Superioridad / Egolatría", "viralidad": "95%", "color": "#e11d48", "psicologia": "Flexing, presumir logros, 'nadie creía en mí'."},
    200: {"nombre": "Coraje (200) [Umbral]", "emocion": "Valentía / Determinación", "viralidad": "93%", "color": "#16a34a", "psicologia": "Superación personal, levantarse tras la caída."},
    250: {"nombre": "Neutralidad (250)", "emocion": "Confianza / Desapego", "viralidad": "82%", "color": "#0d9488", "psicologia": "Cero drama, fluir con la vida con madurez."},
    310: {"nombre": "Voluntad (310)", "emocion": "Optimismo / Enfoque", "viralidad": "88%", "color": "#0284c7", "psicologia": "Mentalidad imparable, fe en el proceso."},
    350: {"nombre": "Aceptación (350)", "emocion": "Perdón / Trascendencia", "viralidad": "92%", "color": "#2563eb", "psicologia": "Cierre de ciclos en paz, soltar rencores."},
    400: {"nombre": "Razón / Sabiduría (400)", "emocion": "Claridad / Discernimiento", "viralidad": "85%", "color": "#4f46e5", "psicologia": "Rap consciente, metáforas profundas."},
    500: {"nombre": "Amor Incondicional (500)", "emocion": "Compasión / Reverencia", "viralidad": "96%", "color": "#7c3aed", "psicologia": "Himnos eternos de amor que erizan la piel."},
    540: {"nombre": "Alegría Serena (540)", "emocion": "Éxtasis / Celebración", "viralidad": "97%", "color": "#c026d3", "psicologia": "Euforia de vivir, fiesta contagiosa, liberación."},
    600: {"nombre": "Paz / Unidad (600)", "emocion": "Serenidad / Trascendencia", "viralidad": "78%", "color": "#059669", "psicologia": "Trascendencia, silencio sonoro y trance pacífico."}
}

# ==============================================================
# 4. GESTIÓN DE SESIÓN Y MEMORIA PERSISTENTE
# ==============================================================
ESTADOS_INICIALES = {
    "texto_input": "",
    "historia_base": "",
    "slider_hawkins": 500,
    "estructura_activa": "Avanzada",
    "secciones_cancion": None,
    "letra_ingles_adaptada": None,
    "guia_produccion": None,
    "lluvia_ideas_activas": None,
    "toggle_prechorus_repetir": False,
    "toggle_chorus_l1_l3": False,
    "nivel_recursos": "2. Equilibrado (Hitmaker Pop)"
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
# 6. MODULADOR HAWKINS & MOTOR DE LLUVIA DE 10 IDEAS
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

def generar_lluvia_10_ideas(tema_base: str, api_key: str):
    client = get_groq_client(api_key)
    prompt = f"""Eres un director creativo y compositor musical de élite.
El usuario tiene esta idea o tema semilla:
"{tema_base}"

Tu misión es generar 10 ÁNGULOS EMOCIONALES Y NARRATIVOS TOTALMENTE DIFERENTES basados en el Mapa de Conciencia de David Hawkins.
Cada idea debe ser una frase semilla corta, cantable, visceral y visual, con su respectiva frecuencia Hawkins.

Responde ÚNICAMENTE con un objeto JSON con una clave "ideas" que contenga un arreglo de 10 objetos con esta estructura:
{{
  "ideas": [
    {{"titulo": "🔥 Despecho & Cobro", "frase": "frase cantable aquí", "frecuencia": 150, "emocion": "Ira"}},
    {{"titulo": "💔 El Vacío", "frase": "frase cantable aquí", "frecuencia": 75, "emocion": "Duelo"}},
    {{"titulo": "🦁 Empoderamiento", "frase": "frase cantable aquí", "frecuencia": 200, "emocion": "Coraje"}},
    {{"titulo": "⛓️ Remordimiento", "frase": "frase cantable aquí", "frecuencia": 30, "emocion": "Culpa"}},
    {{"titulo": "🍸 Escape Nocturno", "frase": "frase cantable aquí", "frecuencia": 125, "emocion": "Deseo"}},
    {{"titulo": "🕊️ Cierre en Paz", "frase": "frase cantable aquí", "frecuencia": 350, "emocion": "Aceptación"}},
    {{"titulo": "👁️ Detalle Cinematográfico", "frase": "frase cantable aquí", "frecuencia": 100, "emocion": "Miedo"}},
    {{"titulo": "🎭 Falsa Indiferencia", "frase": "frase cantable aquí", "frecuencia": 50, "emocion": "Apatía"}},
    {{"titulo": "🎙️ Storytime Íntimo", "frase": "frase cantable aquí", "frecuencia": 400, "emocion": "Razón"}},
    {{"titulo": "✨ Trascendencia", "frase": "frase cantable aquí", "frecuencia": 500, "emocion": "Amor"}}
  ]
}}"""

    res, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.7, json_mode=True)
    limpio = re.sub(r'<think>.*?</think>', '', res, flags=re.DOTALL).strip()
    data = json.loads(limpio)
    if isinstance(data, dict) and "ideas" in data:
        return data["ideas"]
    elif isinstance(data, list):
        return data
    else:
        return list(data.values())[0]

# ==============================================================
# 7. PARSER Y COMPILADOR SEGÚN ESTRUCTURA EXACTA
# ==============================================================
def limpiar_versos(texto: str) -> str:
    t = re.sub(r'<think>.*?</think>', '', texto, flags=re.DOTALL).strip()
    t = re.sub(r'\s*\(\d+\)\s*$', '', t, flags=re.MULTILINE)
    return t.strip()

def parsear_cancion_modular(texto_cancion: str, tipo_estructura: str) -> dict:
    limpio = limpiar_versos(texto_cancion)
    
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
        secciones[clave] = limpiar_versos(match.group(1)) if match else ""

    return secciones

def compilar_cancion_completa(secciones: dict, tipo_estructura: str) -> str:
    if "Simple" in tipo_estructura:
        return f"""[Verse 1]
{secciones.get('verse_1', '')}

[Chorus]
{secciones.get('chorus', '')}

[Verse 2]
{secciones.get('verse_2', '')}

[Chorus]
{secciones.get('chorus', '')}

[Bridge]
{secciones.get('bridge', '')}

[Chorus]
{secciones.get('chorus', '')}

[Chorus Final]
{secciones.get('chorus_final', '')}""".strip()
    else:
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

[Post-Chorus]
{secciones.get('post_chorus', '')}

[Bridge]
{secciones.get('bridge', '')}

[Chorus]
{secciones.get('chorus', '')}

[Chorus Final]
{secciones.get('chorus_final', '')}

[Outro]
{secciones.get('outro', '')}""".strip()

# ==============================================================
# 8. CONFIGURADOR DE INTENSIDAD Y RECURSOS LÍRICOS
# ==============================================================
def obtener_directriz_nivel_recursos(nivel: str, modo_estilo: str) -> str:
    es_simple = "Simple" in modo_estilo
    tono_vocabulario = (
        "Usa vocabulario coloquial, callejero, de conversación real o pop urbano. Cero palabras pedantes de museo."
        if es_simple else
        "Usa metáforas cinematográficas, imágenes visuales elegantes y profundidad lírica poética."
    )

    if "1. Sutil" in nivel:
        return f"""
DOSIS DE RECURSOS LÍRICOS: NIVEL 1 — SUTIL / ATENUADO (MINIMALISTA)
- Prioriza la transparencia, naturalidad absoluta y frases limpias.
- {tono_vocabulario}
- Asonancia vocálica suave interna para buen flow, pero CERO sobrecarga de juegos de palabras.
- Máximo 1 zeugma o juego sutil en toda la canción si surge de forma 100% natural; si suena forzado, NO lo uses.
"""
    elif "2. Equilibrado" in nivel:
        return f"""
DOSIS DE RECURSOS LÍRICOS: NIVEL 2 — EQUILIBRADO / HITMAKER POP (ESTÁNDAR COMERCIAL)
- El balance perfecto de la radio comercial: {tono_vocabulario}
- Incluye 1 ZEUGMA brillante y memorable (un solo verbo que ata un objeto concreto y uno emocional, ej: "te llevaste las maletas y mi tranquilidad").
- Incluye 1 ANTANACLASIS cotidiana (misma palabra repetida con doble sentido, ej: "me pediste tiempo y yo perdí mi tiempo").
- Usa ANÁFORAS rítmicas al inicio de versos clave para clavar el tempo.
- Cuida la ASONANCIA interna para que las líneas tengan cadencia suave al cantar.
"""
    else:  # Nivel 3 - Intenso
        return f"""
DOSIS DE RECURSOS LÍRICOS: NIVEL 3 — INTENSO / MÁXIMO INGENIO (BARRAS PESADAS)
- Alta densidad de recursos líricos de élite. {tono_vocabulario}
- ZEUGMAS marcados que generen punchlines de alto impacto.
- ANTANACLASIS afiladas con juegos de palabras ingeniosos y dobles intenciones.
- ANÁFORAS contundentes que repitan frases rítmicas al inicio de líneas en versos y pre-coros.
- Rimas internas asonantes constantes para un flow hipnótico y técnico.
"""

def obtener_directriz_recurso_literario(recurso: str) -> str:
    if "Personificación" in recurso:
        return (
            "RECURSO POÉTICO DOMINANTE - PERSONIFICACIÓN (PROSOPOPEYA):\n"
            "- Dale vida, voluntad, intenciones y emociones humanas a objetos cotidianos y abstracciones.\n"
            "- Haz que las cosas participen en la historia (la cama te interroga, el teléfono finge estar dormido, "
            "el reloj de la pared se burla del insomnio, las paredes aprendieron tu nombre, el silencio grita)."
        )
    elif "Oxímoron" in recurso:
        return (
            "RECURSO POÉTICO DOMINANTE - OXÍMORON / PARADOJA:\n"
            "- Une conceptos y palabras opuestas en los versos para generar tensión emocional profunda "
            "(un silencio ensordecedor, una dulce herida, arder en el frío, mentiras sinceras, caricia amarga)."
        )
    elif "Sinestesia" in recurso:
        return (
            "RECURSO POÉTICO DOMINANTE - SINESTESIA SENSORIAL:\n"
            "- Cruza y mezcla sentidos físicos en la lírica (probar el frío de tu voz, oír la mirada, "
            "tocar la oscuridad, un perfume amargo, una luz que quema en silencio)."
        )
    elif "Hipérbole" in recurso:
        return (
            "RECURSO POÉTICO DOMINANTE - HIPÉRBOLE ÉPICA:\n"
            "- Usa exageraciones dramáticas poéticas de gran escala emocional (llorar un océano en tu honor, "
            "tardar mil vidas en borrar tu olor, quemar el universo entero antes de pedir perdón)."
        )
    else:
        return "RECURSO POÉTICO: Lenguaje fluido, natural y directo sin artificios impuestos."

# ==============================================================
# 9. MOTOR QUIRÚRGICO DE REGENERACIÓN POR CAJÓN
# ==============================================================
def regenerar_seccion_especifica(
    clave_seccion: str,
    intencion: str,
    cancion_actual: dict,
    tipo_estructura: str,
    frec_num: int,
    modo_estilo: str,
    rima_esquema: str,
    rango_silabas: tuple,
    perspectiva_pov: str,
    recurso_literario: str,
    nivel_recursos: str,
    api_key: str
) -> str:
    client = get_groq_client(api_key)
    frec_info = HAWKINS_SCALE.get(frec_num, HAWKINS_SCALE[500])
    min_sil, max_sil = rango_silabas
    cancion_texto_completo = compilar_cancion_completa(cancion_actual, tipo_estructura)
    coro_actual = cancion_actual.get("chorus", "")

    toggle_pre = st.session_state.get("toggle_prechorus_repetir", False)
    toggle_cho = st.session_state.get("toggle_chorus_l1_l3", False)

    nombres_seccion = {
        "verse_1": "Verso 1 (Plantea la escena inicial y el conflicto)",
        "pre_chorus": "Pre-Coro (Tensión que anticipa el coro)",
        "chorus": "Coro (El gancho central que se repite en toda la canción)",
        "post_chorus": "Post-Coro (MÁXIMO 2 LÍNEAS que recuerda la palabra clave del Coro)",
        "verse_2": "Verso 2 (Evolución de la narrativa)",
        "bridge": "Puente / Bridge (Quiebre armónico y de tempo)",
        "chorus_final": "Coro Final (CIERRE CATÁRTICO Y EXPLOSIVO INDEPENDIENTE)",
        "outro": "Outro (Desvanecimiento o remate)"
    }
    nombre_legible = nombres_seccion.get(clave_seccion, clave_seccion)
    
    if clave_seccion == "post_chorus":
        limite_lineas = "EXACTAMENTE Y MÁXIMO 2 LÍNEAS"
    elif clave_seccion == "pre_chorus" and toggle_pre:
        limite_lineas = "EXACTAMENTE 4 LÍNEAS (Estructura en bloque A - B ➔ A - B)"
    else:
        limite_lineas = "MÁXIMO 4 LÍNEAS"

    if intencion == "potenciar":
        directriz_intencion = "Dale mucho más PUNCH comercial, ganchos rítmicos, contundencia y frases memorables."
    elif intencion == "emotivo":
        directriz_intencion = f"Eleva al máximo la VULNERABILIDAD emocional hacia {frec_info['nombre']} ({frec_info['emocion']}). Que conmueva de verdad."
    else:
        directriz_intencion = "Genera una propuesta completamente FRESCA, NOVEDOSA y DIFERENTE pero fiel al hilo de la historia."

    regla_especifica = ""
    if clave_seccion == "pre_chorus" and toggle_pre:
        regla_especifica = f"""
REGLA VITAL PARA [Pre-Chorus] (TOGGLE DE REPETICIÓN EN BLOQUE A - B ➔ A - B ACTIVO):
- Debe tener EXACTAMENTE 4 LÍNEAS EN TOTAL.
- Estructura obligatoria:
  Línea 1 (Frase A): Primera frase larga de anticipación o tensión.
  Línea 2 (Frase B): Segunda frase complementaria.
  Línea 3 (Frase A repetida): EXACTAMENTE LA MISMA FRASE QUE LA LÍNEA 1.
  Línea 4 (Frase B repetida): EXACTAMENTE LA MISMA FRASE QUE LA LÍNEA 2.
"""
    elif clave_seccion == "chorus" and toggle_cho:
        regla_especifica = f"""
REGLA VITAL PARA [Chorus] (TOGGLE DE GANCHO SIMÉTRICO LÍNEA 1 Y 3 IDÉNTICAS):
- Debe tener EXACTAMENTE 4 LÍNEAS.
- La LÍNEA 1 y la LÍNEA 3 DEBEN SER LA MISMA FRASE GANCHO IDÉNTICA (terminando en la Palabra A).
- ATENCIÓN - PROHIBICIÓN ESTRICTA: Las LÍNEAS 2 y 4 TIENEN TOTALMENTE PROHIBIDO terminar en la Palabra A o repetir la palabra final del gancho.
- Las Líneas 2 y 4 deben rimar entre sí con una palabra y terminación fonética COMPLETAMENTE DIFERENTE (Palabra B).
- Ejemplo:
  Línea 1: Me quiebro antes de que tú me mires (termina en 'mires')
  Línea 2: Guardé el dolor en el rincón del frío (termina en 'frío')
  Línea 3: Me quiebro antes de que tú me mires (termina en 'mires')
  Línea 4: Ya no me ahogo en este amargo río (termina en 'río')
- PROHIBIDO que las 4 líneas terminen con la misma palabra.
"""
    elif clave_seccion == "post_chorus":
        regla_especifica = f"""
REGLA VITAL PARA [Post-Chorus]:
- Debe tener OBLIGATORIAMENTE un MÁXIMO DE 2 LÍNEAS.
- DEBE recordar y repetir la palabra clave o frase gancho del [Chorus]: "{coro_actual}".
- Si usas apoyos entre paréntesis, deben ser coros vocales cantables como "(oh-oh)" o "(baby)", NUNCA acotaciones como "(con ritmo)".
"""
    elif clave_seccion == "chorus_final":
        regla_especifica = f"""
REGLA VITAL PARA [Chorus Final] (CIERRE CATÁRTICO INDEPENDIENTE):
- PROHIBIDO COPIAR EL CORO NORMAL O REPETIR SUS MISMAS RIMAS.
- Debe ser el CIERRE CATÁRTICO Y EXPLOSIVO DE LA CANCIÓN: la liberación definitiva del conflicto bajo {frec_info['nombre']}.
- Si usas coros secundarios entre paréntesis, deben ser frases de eco cantables como "(ya no más)" o "(déjalo arder)", NUNCA direcciones escénicas como "(con furia)" o "(grito desgarrado)".
- Máximo 4 líneas con gramática impecable y natural.
"""

    if "Simple" in modo_estilo:
        estilo_prompt = "ESTILO SIMPLE: Lenguaje cotidiano, directo, universal y popular. Cero palabras rebuscadas. Habla con la verdad simple de la vida diaria."
    else:
        estilo_prompt = "ESTILO DESCRIPTIVO: Poético y cinematográfico. Usa imágenes sensoriales ricas (texturas, frío/calor, objetos, luces, sombras) y metáforas elegantes sin perder el ritmo cantable."

    directriz_poetica = obtener_directriz_recurso_literario(recurso_literario)
    directriz_medidor = obtener_directriz_nivel_recursos(nivel_recursos, modo_estilo)

    prompt = f"""Eres un letrista y productor musical galardonado de élite.

CANCIÓN ACTUAL COMPLETA (CONTEXTO GENERAL):
\"\"\"
{cancion_texto_completo}
\"\"\"

SECCIÓN A REESCRIBIR: {nombre_legible}

MISIÓN:
Reescribe EXCLUSIVAMENTE esta sección con este objetivo:
{directriz_intencion}

{regla_especifica}

{directriz_poetica}

{directriz_medidor}

REGLAS DE ORO INQUEBRANTABLES:
1. LONGITUD: {limite_lineas}.
2. MÉTRICA: Cada verso debe tener rigurosamente entre {min_sil} y {max_sil} sílabas métricas reales.
3. RIMA: Esquema {rima_esquema} (salvo donde los toggles de repetición ordenen igualdad de frases A-B-A-B o 1-3).
   - Prohibido repetir palabras finales innecesariamente fuera de la regla asignada.
4. PERSPECTIVA: Mantén firme la perspectiva {perspectiva_pov}.
5. PROHIBIDAS LAS ACOTACIONES TEATRALES: Cero indicaciones como "(con furia)", "(grito desgarrado)". Solo coros cantables secundarios como "(oh-oh)" o "(ya no más)".
6. GRAMÁTICA LIMPIA: Prohibido cortar frases de forma forzada solo para meter una rima.
7. {estilo_prompt}
8. PROHIBIDO escribir números de sílabas como (8) o (7).
9. Devuelve ÚNICAMENTE los versos de la sección, sin títulos, sin corchetes ni introducciones."""

    salida, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.6)
    return limpiar_versos(salida)

# ==============================================================
# 10. ADAPTACIÓN AL INGLÉS & SUNO (A DEMANDA)
# ==============================================================
def adaptar_cancion_al_ingles_y_produccion(
    secciones_es: dict,
    tipo_estructura: str,
    frec_num: int,
    genero_ritmo: str,
    rima_esquema: str,
    rango_silabas: tuple,
    api_key: str
):
    client = get_groq_client(api_key)
    frec_info = HAWKINS_SCALE.get(frec_num, HAWKINS_SCALE[500])
    cancion_es = compilar_cancion_completa(secciones_es, tipo_estructura)
    min_sil, max_sil = rango_silabas

    prompt = f"""You are a master English hit songwriter and music producer.
Here are the finalized Spanish song lyrics:
\"\"\"
{cancion_es}
\"\"\"

TASKS:
1. Create a radio-ready ENGLISH TRANS-ADAPTATION (rhymed, cadence matching {min_sil}-{max_sil} syllables, scheme {rima_esquema}). 
   - Note: The [Chorus Final] MUST represent an independent cathartic, explosive climax with natural sung backing ad-libs (like "(no more)", "(oh-oh)"), NEVER stage directions.
   - DO NOT add syllable numbers.
2. Create PRODUCTION METATAGS for Suno AI / Udio (BPM, Key, Style prompt, Vocal direction).

FORMAT:
===INGLES===
[Full English lyrics with identical section tags]
===PRODUCCION===
[BPM, Key, Suno/Udio Style Prompt, Vocal notes]"""

    salida, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.5)
    limpio = limpiar_versos(salida)

    patron_en = re.search(r'===\s*INGL[EÉ]S\s*===\s*(.*?)(?====\s*PRODUCCI[OÓ]N\s*===|\Z)', limpio, re.DOTALL | re.IGNORECASE)
    patron_prod = re.search(r'===\s*PRODUCCI[OÓ]N\s*===\s*(.*)', limpio, re.DOTALL | re.IGNORECASE)

    en_txt = patron_en.group(1).strip() if patron_en else limpio
    prod_txt = patron_prod.group(1).strip() if patron_prod else f"Style: {genero_ritmo} | Hawkins: {frec_info['nombre']}"
    return en_txt, prod_txt

# ==============================================================
# 11. BARRA LATERAL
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
        "Los botones integrados dentro de cada cajón actualizan al instante cada sección. "
        "Las modificaciones en Coro y Pre-Coro se sincronizan automáticamente en toda la obra."
    )

    if st.button("🗑️ Limpiar todo el taller"):
        for k, v in ESTADOS_INICIALES.items():
            st.session_state[k] = v
        st.rerun()

# ==============================================================
# 12. PANEL PRINCIPAL: LIENZO DE CREACIÓN
# ==============================================================
st.title("🎵 Alquimia Lírica Pro")
st.caption("Estudio Modular de Composición, Resonancia Hawkins y Recursos Poéticos")

col_top_a, col_top_b, col_top_c = st.columns([1.6, 1.2, 1.2])
with col_top_a:
    st.markdown("#### ✍️ Semilla de Inspiración")
with col_top_b:
    if st.button("🎲 Sorpréndeme"):
        idea_sel, frec_sel = random.choice(IDEAS_COTIDIANAS)
        st.session_state["historia_base"] = idea_sel
        st.session_state["slider_hawkins"] = frec_sel
        st.session_state["lluvia_ideas_activas"] = None
        if api_key_activa:
            with st.spinner("Creando semilla emocional..."):
                frase_mutada = transmutar_semilla_rapida(idea_sel, frec_sel, api_key_activa)
                st.session_state["texto_input"] = frase_mutada
        else:
            st.session_state["texto_input"] = idea_sel
        st.rerun()
with col_top_c:
    btn_lluvia = st.button("💡 Lluvia de 10 Ideas", help="Genera 10 ángulos emocionales distintos de tu tema en la escala Hawkins")

texto_actual = st.text_area(
    "Escribe tu idea/historia o pega versos para componer:",
    value=st.session_state["texto_input"],
    height=90,
    placeholder="Ej: Me bloqueó de todas las redes después de 3 años juntos... o escribe tu historia aquí..."
)
st.session_state["texto_input"] = texto_actual
if texto_actual.strip() and not st.session_state["historia_base"]:
    st.session_state["historia_base"] = texto_actual.strip()

# DISPARADOR DE LA LLUVIA DE 10 IDEAS
if btn_lluvia:
    tema_para_lluvia = st.session_state["texto_input"].strip()
    if not api_key_activa:
        st.error("⚠️ Ingresa tu Groq API Key en la barra lateral.")
    elif not tema_para_lluvia:
        st.warning("Escribe primero un tema o palabra en el cajón superior para generar los 10 ángulos.")
    else:
        with st.spinner("Diseñando 10 ángulos psicológicos en la escala de Hawkins..."):
            try:
                ideas_gen = generar_lluvia_10_ideas(tema_para_lluvia, api_key_activa)
                st.session_state["lluvia_ideas_activas"] = ideas_gen
            except Exception as e:
                st.error(f"Error al generar la lluvia de ideas: {e}")

# DESPLIEGUE DEL PANEL INTERACTIVO DE 10 IDEAS
if st.session_state.get("lluvia_ideas_activas"):
    with st.container(border=True):
        st.markdown("##### 💡 10 Ángulos Psicológicos para tu Canción (Haz clic para usar):")
        for idx, item in enumerate(st.session_state["lluvia_ideas_activas"]):
            c_info, c_btn = st.columns([4, 1.2])
            with c_info:
                frec_num = item.get("frecuencia", 200)
                color_h = HAWKINS_SCALE.get(frec_num, {}).get("color", "#38bdf8")
                st.markdown(
                    f"<b>{idx+1}. {item.get('titulo', '')}</b> "
                    f"<span style='background-color:{color_h}; color:white; padding:1px 6px; border-radius:6px; font-size:11px;'>Hawkins {frec_num}</span><br>"
                    f"<span style='color:#e2e8f0; font-size:13px;'>«{item.get('frase', '')}»</span>", 
                    unsafe_allow_html=True
                )
            with c_btn:
                if st.button("👉 Usar esta", key=f"btn_idea_{idx}", use_container_width=True):
                    st.session_state["texto_input"] = item.get("frase", "")
                    st.session_state["historia_base"] = item.get("frase", "")
                    st.session_state["slider_hawkins"] = item.get("frecuencia", 200)
                    st.session_state["lluvia_ideas_activas"] = None
                    st.rerun()

# ==============================================================
# CONTROLES ARTÍSTICOS, MÉTRICA & MEDIDOR DE RECURSOS
# ==============================================================
st.markdown("##### 🎛️ Dirección Artística & Recursos Poéticos")
col_estruct, col_estilo, col_pov = st.columns(3)

with col_estruct:
    estructura_sel = st.selectbox(
        "Estructura de Canción:",
        options=[
            "Avanzada (Hitmaker Pop)",
            "Simple (Versos - Coros - Puente - Coro Final)"
        ],
        index=0,
        help="Avanzada incluye Pre-Coro y Post-Coro (máx 2 líneas). Simple va directo a versos y coros."
    )
    tipo_estruct_codigo = "Simple" if "Simple" in estructura_sel else "Avanzada"
    st.session_state["estructura_activa"] = tipo_estruct_codigo

with col_estilo:
    modo_estilo_sel = st.selectbox(
        "Estilo Lírico:",
        options=[
            "Simple (Cotidiano / Universal / Directo)",
            "Descriptivo (Poético / Cinematográfico)"
        ],
        index=0,
        help="Simple usa palabras de la vida diaria. Descriptivo crea imágenes sensoriales poéticas."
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

col_recurso, col_rima, col_ritmo = st.columns([1.2, 1, 1])

with col_recurso:
    recurso_poetico_sel = st.selectbox(
        "🎨 Recurso Poético Dominante:",
        options=[
            "🎭 Personificación (Objetos y abstracciones cobran vida)",
            "⚡ Oxímoron / Paradoja (Choque de ideas opuestas)",
            "👁️ Sinestesia Sensorial (Cruce de sentidos: oír luces, probar frío)",
            "💥 Hipérbole Épica (Exageración dramática de gran escala)",
            "🍃 Libre / Ninguno (Fluidez natural sin artificios)"
        ],
        index=0,
        help="La personificación hace que la cama interrogue, el teléfono finja o el silencio grite."
    )

with col_rima:
    rima_sel = st.selectbox(
        "Esquema de Rima:",
        options=["ABAB (Alterna pop)", "AABB (Pareado clásico)", "ABCB (Balada tradicional)", "AAAA (Monorrima contundente)"],
        index=0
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

# NUEVO MEDIDOR DE INTENSIDAD DE RECURSOS LÍRICOS
nivel_recursos_sel = st.select_slider(
    "🎚️ Medidor de Intensidad de Recursos Líricos (Zeugma, Antanaclasis, Anáfora, Asonancia):",
    options=[
        "1. Sutil (Atenuado / Minimalista)",
        "2. Equilibrado (Hitmaker Pop)",
        "3. Intenso (Máximo Ingenio / Barras)"
    ],
    value=st.session_state.get("nivel_recursos", "2. Equilibrado (Hitmaker Pop)"),
    help="Controla la dosis de recursos líricos. Atenúalo si se siente sobrecargado o súbelo si quieres barras más pesadas e ingeniosas."
)
st.session_state["nivel_recursos"] = nivel_recursos_sel

rango_silabas_sel = st.slider(
    "📏 Métrica por verso (Sílabas):",
    min_value=5,
    max_value=16,
    value=(7, 12),
    step=1,
    help="Garantiza que todas las líneas se mantengan en este rango de sílabas para una cuadratura musical precisa."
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
        with st.spinner(f"Componiendo en Estructura {tipo_estruct_codigo} ({modo_estilo_sel})..."):
            try:
                client = get_groq_client(api_key_activa)
                min_sil, max_sil = rango_silabas_sel

                # Comprobar toggles para inicialización
                t_pre_init = st.session_state.get("toggle_prechorus_repetir", False)
                t_cho_init = st.session_state.get("toggle_chorus_l1_l3", False)

                regla_coro_master = """[Chorus]: Exactamente 4 líneas. La Línea 1 y la Línea 3 DEBEN SER LA MISMA FRASE EXACTA (gancho simétrico, terminando en Palabra A). 
ATENCIÓN: Las Líneas 2 y 4 TIENEN PROHIBIDO terminar en la Palabra A; deben terminar en una palabra con rima propia (Palabra B). PROHIBIDO que las 4 líneas terminen en la misma palabra.""" if t_cho_init else "[Chorus]: Máximo 4 líneas (gancho memorable)."
                
                regla_precoro_master = "EXACTAMENTE 4 LÍNEAS en bloque A-B-A-B (Línea 1 = Frase A, Línea 2 = Frase B, Línea 3 = Frase A idéntica, Línea 4 = Frase B idéntica)." if t_pre_init else "De 2 a 4 líneas (tensión anticipatoria)."

                if tipo_estruct_codigo == "Simple":
                    instruccion_secciones = f"""
ARQUITECTURA SIMPLE OBLIGATORIA:
[Verse 1]: Máximo 4 líneas.
{regla_coro_master}
[Verse 2]: Máximo 4 líneas (evolución de la historia).
[Bridge]: Máximo 4 líneas (quiebre musical).
[Chorus Final]: Máximo 4 líneas (CIERRE CATÁRTICO INDEPENDIENTE: resolución emocional máxima con coros cantables secundarios como '(ya no más)' o '(oh-oh)', NO es una simple repetición del coro).
"""
                else:
                    instruccion_secciones = f"""
ARQUITECTURA AVANZADA HITMAKER OBLIGATORIA:
[Verse 1]: Máximo 4 líneas.
[Pre-Chorus]: {regla_precoro_master}
{regla_coro_master}
[Post-Chorus]: EXACTAMENTE Y MÁXIMO 2 LÍNEAS. Debe recordar y repetir la palabra clave del [Chorus] con ad-libs vocales cantables como '(oh-oh)' o '(baby)'.
[Verse 2]: Máximo 4 líneas (evolución de la historia).
[Bridge]: Máximo 4 líneas (quiebre emocional).
[Chorus Final]: Máximo 4 líneas (CIERRE CATÁRTICO INDEPENDIENTE: resolución emocional máxima con coros cantables secundarios como '(ya no más)' o '(oh-oh)', NO es una simple repetición del coro).
[Outro]: De 2 a 4 líneas (desvanecimiento o remate).
"""

                if "Simple" in modo_estilo_sel:
                    estilo_prompt = "ESTILO SIMPLE: Lenguaje universal, cotidiano y directo. Cero palabras rebuscadas. Directo al corazón."
                else:
                    estilo_prompt = "ESTILO DESCRIPTIVO: Poético y cinematográfico. Usa metáforas visuales ricas, texturas, objetos y atmósfera densa."

                directriz_poetica_master = obtener_directriz_recurso_literario(recurso_poetico_sel)
                directriz_medidor_master = obtener_directriz_nivel_recursos(nivel_recursos_sel, modo_estilo_sel)

                prompt = f"""Eres un letrista y productor discográfico de nivel mundial.
Compón una canción completa basada en:
- IDEA: "{texto_base}"
- HAWKINS: {info_frec['nombre']} ({info_frec['emocion']}).
- GÉNERO: {genero_sel} | POV: {narrativa_pov_sel} | RIMA: {rima_sel}.
- MÉTRICA: Cada verso debe tener entre {min_sil} y {max_sil} sílabas métricas reales.
- {estilo_prompt}

{instruccion_secciones}

{directriz_poetica_master}

{directriz_medidor_master}

REGLAS DE ORO OBLIGATORIAS:
1. PROHIBIDA LA RIMA IDÉNTICA O MONORRIMA VAGA: En el coro con gancho simétrico, la Línea 1 y 3 son iguales, pero las Líneas 2 y 4 DEBEN terminar en palabras distintas con una rima propia. Prohibido terminar las 4 líneas con la misma palabra.
2. PROHIBIDAS LAS ACOTACIONES TEATRALES: Cero indicaciones como '(con furia)', '(grito desgarrado)'. Solo coros cantables secundarios como '(oh-oh)' o '(ya no más)'.
3. GRAMÁTICA NATURAL: No fuerces frases truncadas.
4. PROHIBIDO poner números de sílabas entre paréntesis como (8) o (7). La letra debe estar 100% limpia para cantar.
5. EL [Chorus Final] DEBE SER CATÁRTICO E INDEPENDIENTE: representa el punto de máxima liberación y resolución final de la historia.

Entrega la canción estructurada con las etiquetas exactas de cada sección."""

                salida_cruda, _ = llamar_groq_dinamico(client, [{"role": "user", "content": prompt}], temperature=0.6)
                st.session_state["secciones_cancion"] = parsear_cancion_modular(salida_cruda, tipo_estruct_codigo)
                st.session_state["letra_ingles_adaptada"] = None
                st.session_state["guia_produccion"] = None
                
                for c in st.session_state["secciones_cancion"].keys():
                    st.session_state[f"ver_{c}"] = st.session_state.get(f"ver_{c}", 0) + 1
                    
                st.rerun()
            except Exception as e:
                st.error(f"Error al componer: {e}")

# ==============================================================
# 13. ESTUDIO MODULAR DE CAJONES
# ==============================================================
if st.session_state.get("secciones_cancion"):
    secs = st.session_state["secciones_cancion"]
    tipo_est = st.session_state.get("estructura_activa", "Avanzada")

    st.markdown("---")
    st.markdown(f"### 🎛️ Estudio Modular de Canción ({tipo_est})")
    st.caption("Cada cajón contiene sus controles independientes. Las modificaciones en Coro y Pre-Coro se sincronizan automáticamente.")

    def render_cajon_integrado(clave: str, icono: str, titulo: str, subtitulo: str, es_compartido: bool = False):
        with st.container(border=True):
            col_t1, col_t2 = st.columns([3, 1])
            with col_t1:
                st.markdown(
                    f"<span style='font-size:16px; font-weight:bold;'>{icono} {titulo}</span> "
                    f"<span style='font-size:12px; color:#94a3b8;'>({subtitulo})</span>", 
                    unsafe_allow_html=True
                )
            with col_t2:
                if es_compartido:
                    st.markdown("<div style='text-align:right;'><span style='background-color:#0284c7; color:white; padding:2px 8px; border-radius:6px; font-size:11px; font-weight:bold;'>🔗 Vinculado</span></div>", unsafe_allow_html=True)

            # TOGGLE PRE-CHORUS: REPETICIÓN A - B -> A - B (4 LÍNEAS)
            if clave == "pre_chorus":
                t_pre = st.toggle(
                    "🔁 Repetir bloque de 2 frases (A - B ➔ A - B)", 
                    value=st.session_state.get("toggle_prechorus_repetir", False),
                    key="toggle_prechorus_repetir_widget",
                    help="Al activarlo, el Pre-Coro tendrá 4 líneas: Frase A + Frase B repetidas exactamente en bloque (A-B-A-B)."
                )
                st.session_state["toggle_prechorus_repetir"] = t_pre

            # TOGGLE CHORUS: LÍNEA 1 Y 3 IDÉNTICAS (CON RIMAS 2 Y 4 DISTINTAS)
            if clave == "chorus":
                t_cho = st.toggle(
                    "🔁 Gancho simétrico: Línea 1 y 3 idénticas", 
                    value=st.session_state.get("toggle_chorus_l1_l3", False),
                    key="toggle_chorus_l1_l3_widget",
                    help="Al activarlo, la Línea 1 y la Línea 3 serán la misma frase gancho, mientras que las líneas 2 y 4 rimarán con palabras completamente diferentes."
                )
                st.session_state["toggle_chorus_l1_l3"] = t_cho

            ver_actual = st.session_state.get(f"ver_{clave}", 0)
            widget_key = f"txt_{clave}_{ver_actual}"
            val_actual = secs.get(clave, "")

            nuevo_texto = st.text_area(
                label=f"Letra de {titulo}",
                value=val_actual,
                height=95,
                label_visibility="collapsed",
                key=widget_key
            )
            st.session_state["secciones_cancion"][clave] = nuevo_texto

            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button("⚡ Potenciar", key=f"btn_pot_{clave}", use_container_width=True, help="Más gancho comercial y punch lírico"):
                    with st.spinner(f"Potenciando {titulo}..."):
                        res = regenerar_seccion_especifica(
                            clave_seccion=clave,
                            intencion="potenciar",
                            cancion_actual=st.session_state["secciones_cancion"],
                            tipo_estructura=tipo_est,
                            frec_num=frec_seleccionada,
                            modo_estilo=modo_estilo_sel,
                            rima_esquema=rima_sel,
                            rango_silabas=rango_silabas_sel,
                            perspectiva_pov=narrativa_pov_sel,
                            recurso_literario=recurso_poetico_sel,
                            nivel_recursos=nivel_recursos_sel,
                            api_key=api_key_activa
                        )
                        st.session_state["secciones_cancion"][clave] = res
                        st.session_state[f"ver_{clave}"] = ver_actual + 1
                        st.rerun()
            with b2:
                if st.button("💔 Más Emotivo", key=f"btn_emo_{clave}", use_container_width=True, help="Mayor vulnerabilidad según Hawkins"):
                    with st.spinner(f"Profundizando {titulo}..."):
                        res = regenerar_seccion_especifica(
                            clave_seccion=clave,
                            intencion="emotivo",
                            cancion_actual=st.session_state["secciones_cancion"],
                            tipo_estructura=tipo_est,
                            frec_num=frec_seleccionada,
                            modo_estilo=modo_estilo_sel,
                            rima_esquema=rima_sel,
                            rango_silabas=rango_silabas_sel,
                            perspectiva_pov=narrativa_pov_sel,
                            recurso_literario=recurso_poetico_sel,
                            nivel_recursos=nivel_recursos_sel,
                            api_key=api_key_activa
                        )
                        st.session_state["secciones_cancion"][clave] = res
                        st.session_state[f"ver_{clave}"] = ver_actual + 1
                        st.rerun()
            with b3:
                if st.button("🔄 Alternativa", key=f"btn_alt_{clave}", use_container_width=True, help="Otra propuesta fresca con la misma rima"):
                    with st.spinner(f"Creando alternativa para {titulo}..."):
                        res = regenerar_seccion_especifica(
                            clave_seccion=clave,
                            intencion="alternativa",
                            cancion_actual=st.session_state["secciones_cancion"],
                            tipo_estructura=tipo_est,
                            frec_num=frec_seleccionada,
                            modo_estilo=modo_estilo_sel,
                            rima_esquema=rima_sel,
                            rango_silabas=rango_silabas_sel,
                            perspectiva_pov=narrativa_pov_sel,
                            recurso_literario=recurso_poetico_sel,
                            nivel_recursos=nivel_recursos_sel,
                            api_key=api_key_activa
                        )
                        st.session_state["secciones_cancion"][clave] = res
                        st.session_state[f"ver_{clave}"] = ver_actual + 1
                        st.rerun()

    # RENDERIZADO CONDICIONAL SEGÚN ESTRUCTURA SELECCIONADA
    if tipo_est == "Simple":
        sub_cho = "4 líneas (Líneas 1 y 3 iguales • Rimas 2 y 4 distintas)" if st.session_state.get("toggle_chorus_l1_l3") else "Máx 4 líneas • Gancho central (Se repite 3 veces en la canción)"
        render_cajon_integrado("verse_1", "🎙️", "[Verse 1]", "Máx 4 líneas • Plantea escena y conflicto", es_compartido=False)
        render_cajon_integrado("chorus", "💥", "[Chorus]", sub_cho, es_compartido=True)
        render_cajon_integrado("verse_2", "📖", "[Verse 2]", "Máx 4 líneas • Evolución de la historia", es_compartido=False)
        render_cajon_integrado("bridge", "⚡", "[Bridge / Puente]", "Máx 4 líneas • Quiebre musical y catarsis", es_compartido=False)
        render_cajon_integrado("chorus_final", "🔥", "[Chorus Final]", "Máx 4 líneas • CIERRE CATÁRTICO INDEPENDIENTE", es_compartido=False)
    else:
        sub_pre = "4 líneas (A-B-A-B) • Tensión vinculada" if st.session_state.get("toggle_prechorus_repetir") else "2 a 4 líneas • Tensión vinculada"
        sub_cho = "4 líneas (Líneas 1 y 3 iguales • Rimas 2 y 4 distintas)" if st.session_state.get("toggle_chorus_l1_l3") else "Máx 4 líneas • Gancho central vinculado"
        
        render_cajon_integrado("verse_1", "🎙️", "[Verse 1]", "Máx 4 líneas • Plantea escena y conflicto", es_compartido=False)
        render_cajon_integrado("pre_chorus", "⏳", "[Pre-Chorus]", sub_pre, es_compartido=True)
        render_cajon_integrado("chorus", "💥", "[Chorus]", sub_cho, es_compartido=True)
        render_cajon_integrado("post_chorus", "🪩", "[Post-Chorus]", "MÁXIMO 2 LÍNEAS • Recuerda la palabra clave del Coro", es_compartido=True)
        render_cajon_integrado("verse_2", "📖", "[Verse 2]", "Máx 4 líneas • Evolución narrativa", es_compartido=False)
        render_cajon_integrado("bridge", "⚡", "[Bridge / Puente]", "Máx 4 líneas • Quiebre musical", es_compartido=False)
        render_cajon_integrado("chorus_final", "🔥", "[Chorus Final]", "Máx 4 líneas • CIERRE CATÁRTICO INDEPENDIENTE", es_compartido=False)
        render_cajon_integrado("outro", "🚪", "[Outro]", "2 a 4 líneas • Desvanecimiento o remate", es_compartido=False)

    # VISTA PREVIA Y CONSOLIDACIÓN MAESTRA
    st.markdown("---")
    st.markdown(f"#### 🎼 Canción Completa Ensamblada ({tipo_est} - Español)")
    cancion_final_es = compilar_cancion_completa(st.session_state["secciones_cancion"], tipo_est)
    st.code(cancion_final_es, language="markdown")

    # BOTÓN PARA GENERAR VERSIÓN EN INGLÉS Y SUNO
    st.markdown(" ")
    if st.button("🇺🇸 Adaptar Canción Definitiva al Inglés & Guía Suno/Udio", type="secondary", use_container_width=True):
        if not api_key_activa:
            st.error("⚠️ Ingresa tu Groq API Key en la barra lateral.")
        else:
            with st.spinner("Creando adaptación cantable al inglés y metatags de producción..."):
                try:
                    en_txt, prod_txt = adaptar_cancion_al_ingles_y_produccion(
                        secciones_es=st.session_state["secciones_cancion"],
                        tipo_estructura=tipo_est,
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
