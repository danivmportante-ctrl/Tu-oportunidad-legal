"""
==============================================================================
TU OPORTUNIDAD LEGAL ⚖️
------------------------------------------------------------------------------
Prototipo funcional en Streamlit desarrollado para una tesis de investigación
sobre la responsabilidad civil contractual de los abogados bajo la figura de
"pérdida de oportunidad", cuando su negligencia perjudica a su cliente y el
proceso disciplinario (ante la Comisión Nacional de Disciplina Judicial) no
repara el daño económico causado.

Qué hace este prototipo:
  1. MÓDULO 1 (Evaluación): un cuestionario de 8 preguntas en lenguaje
     cotidiano que calcula un porcentaje de viabilidad, un semáforo
     (🟢🟡🔴), un checklist de los 3 criterios de la tesis y un simulador
     de indemnización aproximada.
  2. MÓDULO 2 (Aprende): contenido educativo en tono coloquial, con los
     3 casos reales de la tesis y un glosario interactivo.

⚠️ IMPORTANTE: esta app es un PROTOTIPO ACADÉMICO con fines de investigación
y orientación educativa. El resultado que entrega NO es un concepto jurídico
vinculante ni reemplaza la asesoría de un abogado titulado.

Cómo ejecutar:
    pip install streamlit
    streamlit run tu_oportunidad_legal.py

Requisitos: Python 3.9+, Streamlit (única dependencia externa).
==============================================================================
"""

import streamlit as st


# ==============================================================================
# 1) CONFIGURACIÓN DE LA PÁGINA
# ==============================================================================
# st.set_page_config debe ser la PRIMERA instrucción de Streamlit que se
# ejecuta en el script. Como no tenemos un logo, usamos un emoji como ícono.
st.set_page_config(
    page_title="Tu Oportunidad Legal",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==============================================================================
# 2) CONSTANTES DE NAVEGACIÓN
# ==============================================================================
# Se definen como constantes (en vez de escribir el texto suelto varias
# veces) para evitar errores de digitación al comparar strings entre el
# sidebar y los botones de "Evaluar mi caso" del Módulo 2.
PAGINA_EVALUACION = "📋 Evaluación"
PAGINA_APRENDE = "📚 Aprende sobre tus derechos"


# ==============================================================================
# 3) ESTILOS (CSS personalizado con colores institucionales)
# ==============================================================================
# Paleta: azul oscuro (institucional/confianza), verde (esperanza/acción)
# y blanco (limpieza). El semáforo usa los colores universales rojo/
# amarillo/verde para que se reconozcan de inmediato.
def inyectar_css():
    """Inyecta CSS personalizado para darle identidad visual a la app."""
    st.markdown(
        """
        <style>
        :root {
            --azul-oscuro: #0B2E4F;
            --azul-medio: #1B4B73;
            --verde: #1E8A5F;
            --verde-claro: #E8F5EE;
            --gris-fondo: #F5F7FA;
            --texto: #1F2937;
        }

        /* Encabezado principal de la app */
        .encabezado-app {
            background: linear-gradient(135deg, var(--azul-oscuro), var(--azul-medio));
            color: #FFFFFF;
            padding: 1.4rem 1.8rem;
            border-radius: 14px;
            margin-bottom: 1.6rem;
        }
        .encabezado-app h1 {
            margin: 0;
            color: #FFFFFF !important;
            font-size: 1.9rem;
        }
        .encabezado-app p {
            margin: 0.35rem 0 0 0;
            opacity: 0.92;
            font-size: 1rem;
        }

        /* Tarjetas de resultado (score / semáforo) */
        .tarjeta {
            border-radius: 14px;
            padding: 1.4rem;
            background: #FFFFFF;
            box-shadow: 0 2px 10px rgba(11, 46, 79, 0.10);
            border-left: 8px solid var(--azul-oscuro);
            margin-bottom: 0.8rem;
        }
        .tarjeta-verde { border-left-color: #2E7D32; background: #F1F8F4; }
        .tarjeta-amarillo { border-left-color: #F5A623; background: #FFF9EC; }
        .tarjeta-rojo { border-left-color: #C62828; background: #FDF1F0; }
        .tarjeta-simulador { border-left-color: var(--verde); background: var(--verde-claro); }

        .tarjeta .emoji-grande { font-size: 2.8rem; text-align: center; }
        .tarjeta .porcentaje-grande {
            font-size: 2.4rem; font-weight: 800; text-align: center; color: var(--texto);
        }
        .tarjeta .subtexto-centrado { text-align: center; font-weight: 600; color: var(--texto); }

        /* Botones */
        .stButton > button {
            background-color: var(--azul-oscuro);
            color: #FFFFFF;
            border-radius: 8px;
            border: none;
            font-weight: 600;
            padding: 0.5rem 1.1rem;
        }
        .stButton > button:hover {
            background-color: var(--verde);
            color: #FFFFFF;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: var(--gris-fondo);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 4) CONTENIDO DEL CUESTIONARIO: preguntas, opciones y puntajes
# ==============================================================================
# Cada pregunta tiene su lista de opciones (para los radio buttons) y su
# tabla de puntajes asociada. Usamos las MISMAS cadenas de texto en ambos
# lugares para que no haya desajustes al calcular el puntaje.

OPCIONES_P1 = ["Sí", "No", "No estoy seguro"]
OPCIONES_P2 = ["Sí", "No"]
OPCIONES_P3 = ["Sí, era muy fuerte", "Más o menos", "No, era muy difícil"]
OPCIONES_P4 = ["Sí, claramente", "Me dijo muy poco", "No me explicó nada"]
OPCIONES_P5 = ["Sí, bajaron mucho", "Tal vez bajaron un poco", "No cambiaron"]
OPCIONES_P6 = ["Sí", "No", "No sé"]
OPCIONES_P7 = ["Sí", "No"]
OPCIONES_P8 = ["Mala fe", "Descuidado", "No sé"]

# Diccionario de puntajes: PUNTAJES["p1"]["Sí"] -> 20, etc.
PUNTAJES = {
    "p1": {"Sí": 20, "No": -10, "No estoy seguro": 0},
    "p2": {"Sí": 15, "No": -5},
    "p3": {"Sí, era muy fuerte": 25, "Más o menos": 10, "No, era muy difícil": -10},
    "p4": {"Sí, claramente": -5, "Me dijo muy poco": 5, "No me explicó nada": 15},
    "p5": {"Sí, bajaron mucho": 20, "Tal vez bajaron un poco": 5, "No cambiaron": -15},
    "p6": {"Sí": -10, "No": 10, "No sé": 0},
    "p7": {"Sí": 10, "No": -5},
    "p8": {"Mala fe": 15, "Descuidado": 5, "No sé": 0},
}

# El puntaje mínimo/máximo teórico se calcula DINÁMICAMENTE a partir de
# PUNTAJES, en vez de escribir "-60" y "130" a mano. Así, si en el futuro
# se ajustan los pesos de cada pregunta, la normalización a 0-100% se
# recalcula sola y sigue siendo coherente.
PUNTAJE_MAX_TEORICO = sum(max(opciones.values()) for opciones in PUNTAJES.values())
PUNTAJE_MIN_TEORICO = sum(min(opciones.values()) for opciones in PUNTAJES.values())


# ==============================================================================
# 5) CONTENIDO EDUCATIVO (Módulo 2)
# ==============================================================================

TEXTO_SECCION_1 = """
Imagina que tu abogado comete un error grave en tu proceso. Tú, indignado con
justa razón, vas y pones una queja ante la **Comisión Nacional de Disciplina
Judicial**. ¿Qué puede pasar? Con suerte, después de un buen tiempo, sancionan
al abogado: una multa, una suspensión para que no pueda ejercer por un
período... y ya.

**El problema es este: a ti no te devuelven ni un peso.** El dinero que
perdiste, la oportunidad que se esfumó, el tiempo de tu vida que invertiste en
ese proceso... nada de eso se repara con una sanción disciplinaria. El
disciplinario castiga al abogado, no repara al cliente.

**El caso de Samuel (Ossa Yepes)** lo muestra de forma muy dura: su abogado
tenía apenas 5 días para sustentar una apelación que podía sacarlo de la
cárcel, y dejó pasar el plazo sin hacer nada. Sin apelación no hubo revisión
de un juez de segunda instancia. Samuel se quedó preso, pagando las
consecuencias de un error que no cometió él, sino su abogado.

**¿La conclusión?** Quejarse ante disciplina judicial no es suficiente. Si
quieres que te reparen el daño económico y personal que sufriste, el camino
es demandar a tu abogado por la vía **civil**. De eso se trata esta
herramienta.
"""

TEXTO_SECCION_2 = """
Piénsalo así: tu abogado pasó años estudiando códigos, leyes y sentencias. Tú,
seguramente, no. Esa diferencia de conocimiento crea una diferencia enorme de
**poder** entre los dos.

Un sociólogo llamado **Pierre Bourdieu** explicaba algo muy útil para
entender esto: el derecho funciona casi como un idioma que solo algunos
manejan bien, y quienes lo dominan (los abogados, los jueces) tienen una
especie de **monopolio** sobre ese lenguaje y ese conocimiento.

Tú confías en tu abogado *precisamente* porque él sabe lo que tú no sabes. Le
entregas tu caso, tu tiempo, muchas veces tu tranquilidad y tu futuro. Por eso,
cuando el abogado se equivoca por descuido, no es un error cualquiera: es el
fallo de la persona en la que confiaste justo por su conocimiento experto.

**¿La conclusión?** Como el abogado tiene ese "súper poder" del conocimiento
jurídico, la ley debe exigirle que responda con seriedad cuando ese poder se
usa mal o con descuido. La **responsabilidad civil** es la herramienta que
existe para equilibrar esa balanza.
"""

TEXTO_SECCION_3 = """
Aquí viene un concepto clave de la tesis, explicado fácil: la **pérdida de
oportunidad**. Significa que puedes reclamar una indemnización así no
estuvieras 100% seguro de que ibas a ganar tu caso original.

**La analogía del bus:** vas corriendo para alcanzarlo. No sabes con
certeza absoluta si ese bus te iba a llevar exactamente a tu destino, pero
tenías una buena chance real de subirte e intentarlo. De repente, alguien te
empuja a propósito y te hace perder el bus. Nunca vas a saber con seguridad
qué hubiera pasado si te subes... pero sí es clarísimo que **perdiste tu
oportunidad de intentarlo**. Y eso, aunque no sea una certeza absoluta, se
puede indemnizar.

Con tu caso legal pasa algo parecido: tal vez no había una certeza absoluta de
que ibas a ganar el proceso original, pero si tenías una oportunidad seria y
real de ganarlo, y tu abogado la hizo desaparecer por su error, la ley
reconoce que perdiste algo valioso — no una fantasía, sino una **chance real**.

En Colombia, tanto la Corte Suprema de Justicia (ver, por ejemplo, la
sentencia **SC456-2024**) como el Consejo de Estado han reconocido este tipo
de daño en distintas decisiones.
"""

TEXTO_SECCION_4 = """
Para que un caso de pérdida de oportunidad funcione, generalmente se revisan
tres cosas. Aquí te las explicamos con ejemplos cotidianos:

**1️⃣ El abogado no hizo su tarea:** como cuando en el colegio no entregabas
un trabajo a tiempo. Aquí, "no hacer la tarea" puede ser no apelar, no
presentar la demanda a tiempo, o dejar vencer un plazo importante.

**2️⃣ Tenías una oportunidad real:** no basta con decir "yo creo que hubiera
ganado". Tiene que haber pruebas, argumentos y una situación que realmente
tuviera buenas posibilidades — no una simple ilusión o una corazonada.

**3️⃣ Perdiste una oportunidad grande:** el error de tu abogado no fue un
detalle menor: literalmente te quitó (o redujo drásticamente) la posibilidad
de ganar, y ya no puedes "volver a intentarlo" en ese mismo proceso.

Estos tres filtros son, precisamente, los que evalúa el cuestionario del
Módulo 1 de esta herramienta.
"""

TEXTO_CASO_SAMUEL = """
Samuel confió en su abogado para apelar una decisión que lo mantenía en
prisión. El abogado tenía apenas **5 días** para sustentar el recurso...
y dejó pasar el plazo sin hacer nada. Sin apelación, no hubo revisión de
segunda instancia. Samuel se quedó en la cárcel, pagando por un error que
no fue suyo.
"""

TEXTO_CASO_QUINTERO = """
La abogada de **Urbano Quintero** llevaba un proceso de reparación directa
contra la Fiscalía. El plazo para presentar la demanda (el término de
caducidad) se estaba acabando... y la abogada lo dejó vencer. Cuando por
fin se radicó la demanda, ya era demasiado tarde: el juez ni siquiera pudo
estudiar el fondo del caso.
"""

TEXTO_CASO_CHAPARRO = """
En un proceso de restitución de inmueble, el abogado de la familia
**Chaparro Villalba** dejó vencer varios términos procesales clave. Como
consecuencia, sus clientes terminaron siendo desalojados de su propio
hogar, sin haber podido defender su caso a tiempo.
"""

GLOSARIO = {
    "Caducidad": (
        "Es como la fecha de vencimiento de un tiquete. Si no demandas antes "
        "de esa fecha, el juez ya no te escucha, sin importar qué tan bueno "
        "sea tu caso."
    ),
    "Lex artis": (
        "Son las reglas mínimas que debe seguir un profesional (en este caso, "
        "un abogado) para hacer bien su trabajo. Si no las sigue, se dice que "
        "actuó por fuera de la \"lex artis\"."
    ),
    "Carga probatoria": (
        "Define quién tiene que presentar las pruebas en un proceso. "
        "Normalmente le corresponde a quien demanda, pero en estos casos el "
        "abogado suele tener que demostrar que NO actuó de forma negligente."
    ),
}


# ==============================================================================
# 6) FUNCIONES AUXILIARES
# ==============================================================================

def formatear_pesos(valor):
    """
    Da formato de pesos colombianos a un número.
    Ejemplo: formatear_pesos(45250000) -> "$45.250.000 COP"

    Manejo de errores: si el valor no se puede convertir a número,
    devolvemos "$0 COP" en vez de romper la aplicación.
    """
    try:
        valor_entero = int(round(float(valor)))
    except (ValueError, TypeError):
        return "$0 COP"
    # Truco: Python formatea con coma como separador de miles por defecto;
    # como en Colombia se usa el punto, simplemente reemplazamos el símbolo.
    valor_formateado = f"{valor_entero:,}".replace(",", ".")
    return f"${valor_formateado} COP"


def evaluar_criterios(respuestas):
    """
    Evalúa el cumplimiento de los 3 criterios (filtros) de la tesis a
    partir de las respuestas del usuario. Devuelve un diccionario con el
    nombre, ícono (✅/🟡/❌) y estado de cada criterio.
    """
    criterios = {}

    # --- Criterio 1: Actuación u omisión procesal ---
    # Se cumple si P1 o P2 = "Sí". Si P1 quedó en duda, marcamos "Dudoso"
    # en vez de "No cumple", porque literalmente el usuario no está seguro.
    if respuestas.get("p1") == "Sí" or respuestas.get("p2") == "Sí":
        criterios["1"] = {
            "nombre": "Actuación u omisión procesal",
            "icono": "✅",
            "estado": "Cumple",
        }
    elif respuestas.get("p1") == "No estoy seguro":
        criterios["1"] = {
            "nombre": "Actuación u omisión procesal",
            "icono": "🟡",
            "estado": "Dudoso",
        }
    else:
        criterios["1"] = {
            "nombre": "Actuación u omisión procesal",
            "icono": "❌",
            "estado": "No cumple",
        }

    # --- Criterio 2: Razonable certidumbre de posibilidad de resultado ---
    # Según la tesis, se cumple si P3 es "Muy fuerte" o "Más o menos".
    # Igual distinguimos el ícono para que el usuario vea el matiz.
    if respuestas.get("p3") == "Sí, era muy fuerte":
        criterios["2"] = {
            "nombre": "Razonable certidumbre de resultado",
            "icono": "✅",
            "estado": "Cumple",
        }
    elif respuestas.get("p3") == "Más o menos":
        criterios["2"] = {
            "nombre": "Razonable certidumbre de resultado",
            "icono": "🟡",
            "estado": "Cumple, con dudas",
        }
    else:
        criterios["2"] = {
            "nombre": "Razonable certidumbre de resultado",
            "icono": "❌",
            "estado": "No cumple",
        }

    # --- Criterio 3: Disminución apreciable de posibilidades ---
    # Se cumple estrictamente si P5 = "Bajaron mucho". Si bajaron "un
    # poco", lo marcamos como dudoso en vez de un "no cumple" tajante.
    if respuestas.get("p5") == "Sí, bajaron mucho":
        criterios["3"] = {
            "nombre": "Disminución apreciable de posibilidades",
            "icono": "✅",
            "estado": "Cumple",
        }
    elif respuestas.get("p5") == "Tal vez bajaron un poco":
        criterios["3"] = {
            "nombre": "Disminución apreciable de posibilidades",
            "icono": "🟡",
            "estado": "Dudoso",
        }
    else:
        criterios["3"] = {
            "nombre": "Disminución apreciable de posibilidades",
            "icono": "❌",
            "estado": "No cumple",
        }

    return criterios


def generar_resumen(respuestas, criterios, porcentaje, semaforo):
    """
    Arma, en una lista de bloques de texto (markdown), un resumen
    personalizado que explica en palabras simples por qué se llegó a este
    resultado y qué se recomienda hacer a continuación.
    """
    partes = []

    # --- Mensaje principal según el semáforo ---
    if semaforo["color"] == "verde":
        partes.append(
            "**Con lo que nos contaste, tu situación muestra varias señales "
            "que suelen ser importantes en este tipo de casos.** Esto no "
            "garantiza que vayas a ganar una demanda, pero sí sugiere que "
            "vale mucho la pena que un abogado revise tu caso formalmente."
        )
    elif semaforo["color"] == "amarillo":
        partes.append(
            "**Tu caso tiene algunos puntos a favor, pero también hay cosas "
            "que no quedaron del todo claras.** Esto no significa que no "
            "tengas caso: significa que conviene reunir más información "
            "antes de decidir si demandar o no."
        )
    else:
        partes.append(
            "**Con la información que nos diste, tu caso podría enfrentar "
            "retos importantes para prosperar por esta vía.** Ojo: esto no "
            "es un \"no\" definitivo, cada caso tiene detalles particulares "
            "que esta herramienta no puede capturar del todo, así que una "
            "consulta profesional puede aclarar mejor tu panorama."
        )

    # --- Explicación de los 3 criterios evaluados ---
    partes.append("**¿Por qué este resultado?** Así quedaron los 3 elementos clave de tu caso:")
    detalle_criterios = "\n".join(
        f"- {c['icono']} **{c['nombre']}:** {c['estado']}" for c in criterios.values()
    )
    partes.append(detalle_criterios)

    # --- Alerta específica: posible caducidad (más de 1 año) ---
    if respuestas.get("p6") == "Sí":
        partes.append(
            "⏰ **Atención especial:** nos contaste que ya pasó más de un año "
            "desde el error de tu abogado. En este tipo de casos suelen "
            "existir plazos legales (de caducidad o prescripción) que, una "
            "vez vencidos, pueden impedir que demandes, sin importar qué tan "
            "sólido sea el resto de tu caso. Por eso, **te recomendamos "
            "hablar con un abogado lo antes posible** para que confirme si "
            "todavía estás a tiempo."
        )

    # --- Alerta específica: falta de prueba documental de la relación ---
    if respuestas.get("p7") == "No":
        partes.append(
            "📄 Notamos que todavía no cuentas con un documento que pruebe "
            "que contrataste a tu abogado. Esto no elimina tu caso, pero sí "
            "es importante que busques otras pruebas: mensajes de texto o "
            "WhatsApp, correos electrónicos, comprobantes de pago, testigos, "
            "o cualquier constancia de esa relación."
        )

    # --- Próximos pasos generales ---
    partes.append(
        "**¿Qué puedes hacer ahora?**\n"
        "1. Reúne todas las pruebas que tengas (documentos, mensajes, correos, testigos).\n"
        "2. Escribe una línea de tiempo con las fechas clave de tu proceso.\n"
        "3. Busca una consulta con un abogado especializado en responsabilidad civil "
        "para que revise tu caso en detalle."
    )

    partes.append(
        "_Recuerda: este resultado es una orientación educativa generada por "
        "un prototipo de investigación (porcentaje calculado: {}%), no un "
        "diagnóstico legal definitivo ni un concepto jurídico vinculante._".format(porcentaje)
    )

    return partes


def calcular_resultado(respuestas):
    """
    Función principal de evaluación. Recibe el diccionario de respuestas
    (p1..p8) y devuelve un diccionario con:
      - puntaje_bruto: suma directa de puntos según PUNTAJES
      - porcentaje: puntaje normalizado a una escala de 0 a 100
      - semaforo: color/emoji/texto según el porcentaje
      - criterios: cumplimiento de los 3 filtros de la tesis
      - resumen: lista de bloques de texto explicando el resultado

    Incluye manejo básico de errores: si algo falla en el cálculo (por
    ejemplo, una respuesta inesperada), se muestra un mensaje amigable en
    vez de que la aplicación se caiga con un error técnico.
    """
    try:
        # 1. Sumar el puntaje bruto según las respuestas seleccionadas.
        puntaje_bruto = 0
        for pregunta, respuesta in respuestas.items():
            if respuesta is None:
                # No debería pasar (se valida antes de llamar a esta
                # función), pero lo dejamos como salvaguarda extra.
                raise ValueError(f"La pregunta '{pregunta}' no fue respondida.")
            puntaje_bruto += PUNTAJES[pregunta].get(respuesta, 0)

        # 2. Normalizar a una escala de 0-100 usando el mínimo y máximo
        #    teóricos posibles, para que el resultado sea proporcional.
        rango = PUNTAJE_MAX_TEORICO - PUNTAJE_MIN_TEORICO
        porcentaje = ((puntaje_bruto - PUNTAJE_MIN_TEORICO) / rango) * 100
        porcentaje = int(round(max(0, min(100, porcentaje))))  # aseguramos 0-100

        # 3. Determinar el semáforo según el porcentaje.
        if porcentaje >= 70:
            semaforo = {"color": "verde", "emoji": "🟢", "texto": "Alta probabilidad"}
        elif porcentaje >= 40:
            semaforo = {"color": "amarillo", "emoji": "🟡", "texto": "Probabilidad media / dudosa"}
        else:
            semaforo = {"color": "rojo", "emoji": "🔴", "texto": "Probabilidad baja"}

        # 4. Evaluar los 3 criterios de la tesis.
        criterios = evaluar_criterios(respuestas)

        # 5. Generar el resumen personalizado.
        resumen = generar_resumen(respuestas, criterios, porcentaje, semaforo)

        return {
            "puntaje_bruto": puntaje_bruto,
            "porcentaje": porcentaje,
            "semaforo": semaforo,
            "criterios": criterios,
            "resumen": resumen,
        }

    except Exception as error:
        st.error(
            "⚠️ Ocurrió un problema calculando tu resultado. Por favor vuelve "
            f"a intentarlo. (Detalle técnico: {error})"
        )
        return None


# ==============================================================================
# 7) INICIALIZACIÓN DE session_state
# ==============================================================================

def inicializar_estado():
    """
    Crea, la primera vez que se carga la app, todas las llaves de
    session_state que se usan a lo largo del programa. Así garantizamos
    que las respuestas y resultados NO se pierdan al cambiar de página
    (sidebar) ni al hacer clic en otros botones.
    """
    valores_por_defecto = {
        "evaluacion_completa": False,
        "respuestas": {},
        "resultado": None,
        "pagina_actual": PAGINA_EVALUACION,
    }
    for clave, valor in valores_por_defecto.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor


# ==============================================================================
# 8) COMPONENTES DE INTERFAZ (render)
# ==============================================================================

def mostrar_encabezado():
    """Banner superior con el nombre e identidad de la app."""
    st.markdown(
        """
        <div class="encabezado-app">
            <h1>⚖️ Tu Oportunidad Legal</h1>
            <p>Descubre si tu abogado pudo haberte perjudicado con su
            negligencia — y qué puedes hacer al respecto.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar():
    """
    Dibuja la barra lateral: identidad de la app, navegación entre
    Módulo 1 y Módulo 2, y un aviso legal breve siempre visible.
    Devuelve la página actualmente seleccionada.
    """
    st.sidebar.markdown(
        """
        <div style="text-align:center; padding: 0.3rem 0 1rem 0;">
            <div style="font-size:2.3rem;">⚖️</div>
            <div style="font-size:1.15rem; font-weight:800; color:#0B2E4F;">
                Tu Oportunidad Legal
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    opciones_navegacion = [PAGINA_EVALUACION, PAGINA_APRENDE]

    # Usamos el índice calculado a partir de session_state para poder
    # "redirigir" al Módulo 1 desde los botones del Módulo 2 (sección de
    # historias reales), sin depender de tocar directamente la key del
    # widget de radio.
    pagina = st.sidebar.radio(
        "Navegación",
        opciones_navegacion,
        index=opciones_navegacion.index(st.session_state.pagina_actual),
        key="radio_navegacion",
    )
    st.session_state.pagina_actual = pagina

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "**⚠️ Aviso importante**\n\n"
        "Esta es una herramienta educativa de un proyecto de investigación. "
        "Los resultados son una orientación general y **no reemplazan la "
        "asesoría de un abogado** ni constituyen un concepto jurídico oficial."
    )
    st.sidebar.markdown("---")
    st.sidebar.caption("Prototipo académico · Tesis de investigación")

    return pagina


def mostrar_resultado(resultado):
    """Renderiza el score, semáforo, checklist, resumen y el simulador."""
    if resultado is None:
        st.warning("No pudimos mostrar tu resultado. Por favor vuelve a evaluar tu caso.")
        return

    porcentaje = resultado["porcentaje"]
    semaforo = resultado["semaforo"]
    criterios = resultado["criterios"]

    st.markdown("## 📊 Tu resultado")

    col_score, col_checklist = st.columns([1, 2])

    with col_score:
        st.markdown(
            f"""
            <div class="tarjeta tarjeta-{semaforo['color']}">
                <div class="emoji-grande">{semaforo['emoji']}</div>
                <div class="porcentaje-grande">{porcentaje}%</div>
                <div class="subtexto-centrado">{semaforo['texto']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_checklist:
        st.markdown("#### Checklist de los 3 criterios de la tesis")
        for c in criterios.values():
            st.markdown(f"{c['icono']} **{c['nombre']}** — {c['estado']}")

    with st.expander("🔧 Ver el detalle técnico de este cálculo"):
        st.markdown(
            f"""
            - Puntaje bruto obtenido: **{resultado['puntaje_bruto']} puntos**
            - Rango teórico posible: de **{PUNTAJE_MIN_TEORICO}** a **{PUNTAJE_MAX_TEORICO}** puntos
            - Fórmula de normalización: `(bruto − mínimo) / (máximo − mínimo) × 100`
            - Resultado normalizado: **{porcentaje}%**
            """
        )

    st.markdown("---")
    st.markdown("### 💬 Resumen de tu caso")
    for bloque in resultado["resumen"]:
        st.markdown(bloque)

    st.markdown("---")

    # --- Simulador de indemnización (Módulo 1, debajo del resultado) ---
    st.markdown("### 🧮 Simulador de indemnización aproximada")
    st.caption(
        "Ejercicio educativo con una fórmula simplificada: **V = P × B** "
        "(no incluye costas, honorarios ni otros descuentos)."
    )

    valor_demanda = st.slider(
        "💰 Valor aproximado de tu demanda original (en pesos)",
        min_value=0,
        max_value=500_000_000,
        value=50_000_000,
        step=1_000_000,
        key="slider_valor_demanda",
    )
    st.markdown(f"Valor seleccionado: **{formatear_pesos(valor_demanda)}**")

    probabilidad = st.slider(
        "🎲 Probabilidad que crees que tenías de ganar",
        min_value=0,
        max_value=100,
        value=50,
        step=1,
        format="%d%%",
        key="slider_probabilidad",
    )

    indemnizacion_aproximada = (probabilidad / 100) * valor_demanda

    st.markdown(
        f"""
        <div class="tarjeta tarjeta-simulador">
            <div class="subtexto-centrado">Indemnización aproximada (V = P × B):</div>
            <div class="porcentaje-grande">{formatear_pesos(indemnizacion_aproximada)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("")
    if st.button("🔄 Volver a evaluar mi caso desde cero"):
        st.session_state.evaluacion_completa = False
        st.session_state.respuestas = {}
        st.session_state.resultado = None
        st.rerun()


def pagina_evaluacion():
    """Módulo 1: cuestionario interactivo + resultado + simulador."""
    st.markdown("# 📋 Evalúa tu caso")
    st.markdown(
        "Responde estas preguntas con sinceridad. **No necesitas saber de "
        "leyes**, solo cuéntanos qué pasó con tu proceso. Al final te damos "
        "una idea de qué tan viable podría ser tu caso y qué hacer después."
    )
    st.info(
        "ℹ️ **Antes de empezar:** este cuestionario es una herramienta "
        "educativa de un proyecto de investigación. El resultado es una "
        "orientación general, no un diagnóstico legal. Para decisiones "
        "reales, siempre consulta con un abogado."
    )

    # Si ya existe un resultado calculado (guardado en session_state),
    # lo mostramos directamente en vez de repetir el formulario. Esto es
    # lo que permite que el resultado "no se pierda" al cambiar de página.
    if st.session_state.get("evaluacion_completa", False):
        mostrar_resultado(st.session_state.resultado)
        return

    with st.form("formulario_evaluacion"):
        st.markdown("#### Cuéntanos qué pasó")

        p1 = st.radio(
            "1️⃣ ¿Tu abogado dejó pasar una fecha límite importante (venció un "
            "plazo) o no presentó un documento o recurso que debía presentar?",
            OPCIONES_P1, index=None, key="input_p1",
        )
        p2 = st.radio(
            "2️⃣ ¿Tu abogado te prometió que iba a apelar o a interponer un "
            "recurso, pero al final no lo hizo?",
            OPCIONES_P2, index=None, key="input_p2",
        )
        p3 = st.radio(
            "3️⃣ Antes de que tu abogado cometiera el error, ¿tú crees que "
            "tenías un caso fuerte y con buenas pruebas para ganar?",
            OPCIONES_P3, index=None, key="input_p3",
        )
        p4 = st.radio(
            "4️⃣ ¿Tu abogado te explicó claramente los riesgos y las "
            "posibilidades de éxito antes de empezar el proceso?",
            OPCIONES_P4, index=None, key="input_p4",
        )
        p5 = st.radio(
            "5️⃣ ¿Crees que, por culpa del error de tu abogado, tus "
            "posibilidades de ganar se volvieron mucho más bajas o "
            "desaparecieron por completo?",
            OPCIONES_P5, index=None, key="input_p5",
        )
        p6 = st.radio(
            "6️⃣ ¿Ya pasó más de 1 año desde que ocurrió el error del abogado?",
            OPCIONES_P6, index=None, key="input_p6",
        )
        p7 = st.radio(
            "7️⃣ ¿Tienes algún documento (contrato, correo, mensaje) donde "
            "conste que contrataste a ese abogado?",
            OPCIONES_P7, index=None, key="input_p7",
        )
        p8 = st.radio(
            "8️⃣ ¿Crees que tu abogado actuó con mala fe o solo fue descuidado?",
            OPCIONES_P8, index=None, key="input_p8",
        )

        enviado = st.form_submit_button("🔍 Ver mi resultado")

    if enviado:
        respuestas_temp = {
            "p1": p1, "p2": p2, "p3": p3, "p4": p4,
            "p5": p5, "p6": p6, "p7": p7, "p8": p8,
        }
        # --- Manejo básico de errores: detectar preguntas sin responder ---
        faltantes = [k for k, v in respuestas_temp.items() if v is None]

        if faltantes:
            st.error(
                f"⚠️ Te faltó responder {len(faltantes)} pregunta(s). Por "
                "favor responde todas las preguntas antes de continuar."
            )
        else:
            resultado = calcular_resultado(respuestas_temp)
            if resultado is not None:
                st.session_state.respuestas = respuestas_temp
                st.session_state.resultado = resultado
                st.session_state.evaluacion_completa = True
                st.rerun()


def mostrar_historias():
    """Sección 5 del Módulo 2: los 3 casos reales de la tesis."""
    casos = [
        ("Caso Samuel (Ossa Yepes)", TEXTO_CASO_SAMUEL, "btn_caso_samuel"),
        ("Caso Urbano Quintero", TEXTO_CASO_QUINTERO, "btn_caso_quintero"),
        ("Caso Chaparro Villalba", TEXTO_CASO_CHAPARRO, "btn_caso_chaparro"),
    ]
    for titulo, texto, key in casos:
        st.markdown(f"#### ⚖️ {titulo}")
        st.markdown(texto)
        if st.button("👉 Evaluar mi caso con esta herramienta", key=key):
            st.session_state.pagina_actual = PAGINA_EVALUACION
            st.rerun()
        st.markdown("---")


def pagina_aprende():
    """Módulo 2: contenido educativo en pestañas + glosario."""
    st.markdown("# 📚 Aprende sobre tus derechos")
    st.markdown(
        "Aquí te explicamos, en palabras sencillas, los conceptos detrás de "
        "esta herramienta — como si te lo contara un amigo que sabe de leyes."
    )

    tabs = st.tabs([
        "🤔 ¿Por qué quejarme no sirve?",
        "⚖️ El súper poder del abogado",
        "🚌 Pérdida de oportunidad",
        "🔍 Los 3 filtros mágicos",
        "📖 Historias reales",
        "📕 Glosario",
    ])

    with tabs[0]:
        st.markdown("## ¿Por qué solo quejarme no sirve?")
        st.markdown(TEXTO_SECCION_1)

    with tabs[1]:
        st.markdown("## El Súper Poder del Abogado (y por qué debe responder)")
        st.markdown(TEXTO_SECCION_2)

    with tabs[2]:
        st.markdown("## ¿Qué es la Pérdida de Oportunidad?")
        st.markdown(TEXTO_SECCION_3)

    with tabs[3]:
        st.markdown("## Los 3 Filtros Mágicos")
        st.markdown(TEXTO_SECCION_4)

    with tabs[4]:
        st.markdown("## Tres historias reales (para que no te sientas solo)")
        mostrar_historias()

    with tabs[5]:
        st.markdown("## Glosario interactivo")
        st.markdown("Haz clic sobre cada palabra para ver su significado:")
        for termino, definicion in GLOSARIO.items():
            with st.expander(f"📌 {termino}"):
                st.markdown(definicion)


# ==============================================================================
# 9) FUNCIÓN PRINCIPAL
# ==============================================================================

def main():
    inicializar_estado()
    inyectar_css()
    mostrar_encabezado()

    pagina = render_sidebar()

    if pagina == PAGINA_EVALUACION:
        pagina_evaluacion()
    else:
        pagina_aprende()

    st.markdown("---")
    st.caption(
        "⚖️ Tu Oportunidad Legal · Prototipo académico desarrollado para una "
        "tesis de investigación sobre responsabilidad civil de abogados y "
        "pérdida de oportunidad. Este contenido tiene fines educativos y no "
        "constituye asesoría jurídica."
    )


if __name__ == "__main__":
    main()
