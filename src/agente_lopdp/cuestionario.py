"""Preguntas que el agente hace a la empresa.

Hay dos tipos de pregunta:
- "filtro": decide si una obligación aplica (por ejemplo, "¿tratas datos sensibles?").
- "control": pregunta si ya cumples la obligación.

Las respuestas posibles son "si", "no" y "no_se".
"""

from dataclasses import dataclass

RESPUESTAS_VALIDAS = ("si", "no", "no_se")


@dataclass(frozen=True)
class Pregunta:
    id: str
    texto: str
    obligacion: str | None
    tipo: str = "control"  # "control" o "filtro"
    depende_de: str | None = None  # id de una pregunta filtro que debe ser "si" o "no_se"
    ayuda: str = ""


PREGUNTAS: tuple[Pregunta, ...] = (
    Pregunta(
        id="trata_datos",
        texto="¿Tu negocio recoge o guarda datos personales (nombres, cédulas, correos, teléfonos, "
        "direcciones) de clientes, empleados o usuarios?",
        obligacion=None,
        tipo="filtro",
        ayuda="Casi todos los negocios lo hacen: facturas, nómina, lista de clientes, WhatsApp.",
    ),
    Pregunta(
        id="base_legal",
        texto="¿Sabes en qué base legal se apoya cada uso que das a los datos (consentimiento, "
        "contrato, obligación legal o interés legítimo)?",
        obligacion="base_legal",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="consentimiento",
        texto="Cuando pides consentimiento, ¿es una casilla que la persona marca por sí misma, "
        "separada para cada fin, y puede retirarlo cuando quiera?",
        obligacion="consentimiento",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="informacion",
        texto="¿Informas antes de recoger los datos para qué los usas, cuánto tiempo los guardas, con "
        "quién los compartes y cómo ejercer sus derechos (por ejemplo, con una política de privacidad)?",
        obligacion="informacion",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="derechos",
        texto="¿Tienes un correo o formulario para que las personas pidan ver, corregir o borrar sus "
        "datos, y respondes en máximo 15 días?",
        obligacion="derechos",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="portabilidad",
        texto="¿Puedes entregar los datos de una persona en un archivo como CSV o JSON si te lo pide?",
        obligacion="portabilidad",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="trata_sensibles",
        texto="¿Tratas datos sensibles (salud, etnia, religión, orientación sexual, datos biométricos "
        "como huellas o rostro, discapacidad)?",
        obligacion="datos_sensibles",
        tipo="filtro",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="sensibles_control",
        texto="¿Tienes el consentimiento explícito y por escrito de cada persona para esos datos "
        "sensibles (o una excepción del Art. 26 documentada)?",
        obligacion="datos_sensibles",
        depende_de="trata_sensibles",
    ),
    Pregunta(
        id="trata_menores",
        texto="¿Tratas datos de niñas, niños o adolescentes (menores de 18 años)?",
        obligacion="menores",
        tipo="filtro",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="menores_control",
        texto="¿Tienes la autorización del representante legal cuando corresponde, y guardas la evidencia?",
        obligacion="menores",
        depende_de="trata_menores",
    ),
    Pregunta(
        id="usa_automatizadas",
        texto="¿Tomas decisiones sobre personas con un sistema automático (puntajes de crédito, "
        "perfiles, filtros de candidatos)?",
        obligacion="decisiones_automatizadas",
        tipo="filtro",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="automatizadas_control",
        texto="¿Explicas los criterios de esas decisiones y la persona puede pedir revisión humana?",
        obligacion="decisiones_automatizadas",
        depende_de="usa_automatizadas",
    ),
    Pregunta(
        id="seguridad",
        texto="¿Proteges los datos con medidas como contraseñas cifradas, control de quién accede y "
        "respaldos, y las revisas al menos una vez al año?",
        obligacion="seguridad",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="riesgos",
        texto="¿Has hecho una lista de los riesgos de tus datos (robo, pérdida, acceso indebido) y de "
        "qué haces para reducirlos?",
        obligacion="riesgos",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="alto_riesgo",
        texto="¿Haces monitoreo sistemático a gran escala (por ejemplo, cámaras en zonas públicas), "
        "perfiles automáticos con efectos legales o tratas datos sensibles de muchas personas?",
        obligacion="evaluacion_impacto",
        tipo="filtro",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="evaluacion_impacto",
        texto="¿Hiciste una evaluación de impacto antes de empezar ese tratamiento?",
        obligacion="evaluacion_impacto",
        depende_de="alto_riesgo",
    ),
    Pregunta(
        id="sector_publico",
        texto="¿Tu organización es una entidad del sector público?",
        obligacion="delegado",
        tipo="filtro",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="delegado",
        texto="¿Tienes designado un delegado de protección de datos con su contacto publicado?",
        obligacion="delegado",
        depende_de=None,  # se pregunta si sector_publico o alto_riesgo son "si" (ver motor)
    ),
    Pregunta(
        id="vulneraciones",
        texto="¿Tienes un plan para avisar a la Superintendencia en máximo 5 días y a las personas "
        "afectadas en máximo 3 días si hay una filtración de datos?",
        obligacion="vulneraciones",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="usa_proveedores",
        texto="¿Usas proveedores que ven o guardan datos por ti (hosting, CRM, nómina, contador, "
        "agencia de marketing)?",
        obligacion="encargados",
        tipo="filtro",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="contratos_proveedores",
        texto="¿Tienes con cada uno un contrato que diga que solo usan los datos según tus instrucciones "
        "y que los devuelven o destruyen al terminar?",
        obligacion="encargados",
        depende_de="usa_proveedores",
    ),
    Pregunta(
        id="datos_fuera",
        texto="¿Guardas o envías datos fuera de Ecuador (por ejemplo, Google, AWS, Microsoft, "
        "Mailchimp o servidores en otro país)?",
        obligacion="transferencia_internacional",
        tipo="filtro",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="garantias_transferencia",
        texto="¿Revisaste que esos proveedores den garantías de protección de datos y lo informas en tu "
        "política de privacidad?",
        obligacion="transferencia_internacional",
        depende_de="datos_fuera",
    ),
    Pregunta(
        id="registro_nacional",
        texto="¿Registraste tus bases de datos en el Registro Nacional de Protección de Datos Personales?",
        obligacion="registro_nacional",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="privacidad_diseno",
        texto="¿Recoges solo los datos que de verdad necesitas y tienes una política interna de "
        "protección de datos para tu equipo?",
        obligacion="privacidad_diseno",
        depende_de="trata_datos",
    ),
    Pregunta(
        id="conservacion",
        texto="¿Tienes definido cuánto tiempo guardas cada dato y lo eliminas al terminar ese plazo?",
        obligacion="conservacion",
        depende_de="trata_datos",
    ),
)

POR_ID = {p.id: p for p in PREGUNTAS}


def normalizar(respuesta: str) -> str | None:
    """Convierte lo que escribe la persona en "si", "no" o "no_se"."""
    r = respuesta.strip().lower().replace("í", "i").replace("é", "e")
    if r in ("s", "si", "sí", "y", "yes", "1"):
        return "si"
    if r in ("n", "no", "0"):
        return "no"
    if r in ("ns", "no se", "no_se", "nose", "?", "no lo se", "no se.", ""):
        return "no_se"
    return None


def debe_preguntarse(pregunta: Pregunta, respuestas: dict[str, str], forzadas: set[str]) -> bool:
    """Decide si una pregunta aplica según las respuestas previas.

    `forzadas` son preguntas filtro que el escáner ya respondió con "si" porque encontró evidencia
    (por ejemplo, campos de salud en el código).
    """
    if pregunta.id == "delegado":
        return any(
            respuestas.get(f) in ("si", "no_se") or f in forzadas
            for f in ("sector_publico", "alto_riesgo")
        )
    if pregunta.depende_de is None:
        return True
    if pregunta.depende_de in forzadas:
        return True
    return respuestas.get(pregunta.depende_de) in ("si", "no_se")


def preguntar(entrada=input, salida=print, forzadas: set[str] | None = None) -> dict[str, str]:
    """Hace las preguntas en la terminal, una por una."""
    forzadas = forzadas or set()
    respuestas: dict[str, str] = {}
    salida("Responde con: si / no / no se\n")
    for p in PREGUNTAS:
        if p.id in forzadas:
            respuestas[p.id] = "si"
            salida(f"- {p.texto}\n  (Respondida por el análisis del código: sí)\n")
            continue
        if not debe_preguntarse(p, respuestas, forzadas):
            continue
        while True:
            texto = p.texto + (f"\n  Ayuda: {p.ayuda}" if p.ayuda else "")
            valor = normalizar(entrada(f"{texto}\n> "))
            if valor:
                respuestas[p.id] = valor
                break
            salida("  Responde si, no o no se.")
    return respuestas
