"""Catálogo de obligaciones de la LOPDP que revisa el agente.

Cada obligación cita el artículo de la Ley Orgánica de Protección de Datos Personales
(Registro Oficial Suplemento 459, 26 de mayo de 2021) y trae los pasos sugeridos
para cumplirla. Este catálogo es una guía práctica, no asesoría legal.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Obligacion:
    id: str
    titulo: str
    articulos: str
    descripcion: str
    pasos: tuple[str, ...]
    prioridad: int = 2  # 1 = alta, 2 = media, 3 = baja


OBLIGACIONES: tuple[Obligacion, ...] = (
    Obligacion(
        id="base_legal",
        titulo="Base legal para tratar datos",
        articulos="Art. 7",
        descripcion="Cada uso de datos personales necesita una base legítima: consentimiento, "
        "obligación legal, contrato, interés legítimo u otra de las que lista la ley.",
        pasos=(
            "Haz una lista de cada uso que das a los datos (ventas, facturación, marketing, nómina).",
            "Anota junto a cada uso su base legal (consentimiento, contrato, obligación legal, interés legítimo).",
            "Deja de usar los datos en los usos que no tengan base legal.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="consentimiento",
        titulo="Consentimiento válido",
        articulos="Art. 8",
        descripcion="El consentimiento debe ser libre, específico, informado e inequívoco, y la "
        "persona puede retirarlo en cualquier momento.",
        pasos=(
            "Agrega en tus formularios una casilla sin marcar para aceptar la política de privacidad.",
            "Pide un consentimiento separado para cada fin distinto (por ejemplo, marketing aparte).",
            "Guarda cuándo y cómo dio cada persona su consentimiento.",
            "Ofrece una forma simple de retirar el consentimiento (enlace o correo).",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="informacion",
        titulo="Informar a las personas (política de privacidad)",
        articulos="Art. 12",
        descripcion="Antes de recoger datos debes informar para qué se usan, la base legal, el "
        "tiempo de conservación, con quién se comparten, los derechos y cómo reclamar.",
        pasos=(
            "Publica una política de privacidad en tu sitio y en tus formularios.",
            "Incluye: quién eres y cómo contactarte, fines, base legal, plazo de conservación, "
            "destinatarios, transferencias internacionales, derechos y cómo ejercerlos, y el "
            "derecho a reclamar ante la Superintendencia de Protección de Datos Personales.",
            "Si recibes datos de otra fuente, informa a la persona en máximo 30 días o en el primer contacto.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="derechos",
        titulo="Atender los derechos de las personas",
        articulos="Arts. 13 a 16 y 19",
        descripcion="Las personas pueden pedir acceso, rectificación, eliminación, oposición y "
        "suspensión. Las solicitudes de acceso, rectificación, eliminación y oposición se "
        "responden en máximo 15 días.",
        pasos=(
            "Crea un correo o formulario para recibir solicitudes de derechos.",
            "Define quién responde y lleva un registro con la fecha de cada solicitud.",
            "Responde en máximo 15 días y de forma gratuita.",
            "Asegúrate de que tu sistema pueda corregir y borrar los datos de una persona.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="portabilidad",
        titulo="Portabilidad de datos",
        articulos="Art. 17",
        descripcion="La persona puede pedir sus datos en un formato estructurado, común y legible por máquina.",
        pasos=(
            "Agrega una forma de exportar los datos de una persona en CSV o JSON.",
        ),
        prioridad=3,
    ),
    Obligacion(
        id="datos_sensibles",
        titulo="Datos sensibles",
        articulos="Arts. 25 y 26",
        descripcion="Los datos de salud, etnia, religión, orientación sexual, biométricos y otros "
        "sensibles solo se tratan en los casos que permite el Art. 26, como el consentimiento explícito.",
        pasos=(
            "Identifica qué datos sensibles recoges y si de verdad los necesitas.",
            "Pide consentimiento explícito y por escrito para tratarlos, o documenta la excepción del Art. 26 que aplica.",
            "Protégelos con más seguridad: cifrado y acceso solo para quien lo necesita.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="menores",
        titulo="Datos de niñas, niños y adolescentes",
        articulos="Arts. 21 y 24",
        descripcion="Los datos de menores tienen reglas especiales: por lo general se necesita la "
        "autorización de su representante legal.",
        pasos=(
            "Verifica la edad de quien entrega los datos.",
            "Pide la autorización del representante legal cuando corresponda y guarda la evidencia.",
            "No tomes decisiones automatizadas sobre menores.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="decisiones_automatizadas",
        titulo="Decisiones automatizadas",
        articulos="Art. 20",
        descripcion="Si decides algo sobre una persona solo o en parte con un sistema automático "
        "(puntaje, perfil), ella puede pedir explicación, conocer los criterios e impugnar la decisión.",
        pasos=(
            "Documenta qué criterios usa el sistema automático.",
            "Ofrece una forma de pedir revisión humana e impugnar la decisión.",
        ),
        prioridad=2,
    ),
    Obligacion(
        id="seguridad",
        titulo="Medidas de seguridad",
        articulos="Arts. 37 y 41",
        descripcion="Debes aplicar medidas de seguridad adecuadas (cifrado, seudonimización, control "
        "de accesos) y comprobar periódicamente que funcionan.",
        pasos=(
            "Guarda las contraseñas con un hash seguro (bcrypt, argon2 o scrypt), nunca en texto plano.",
            "Saca las claves y contraseñas del código y ponlas en variables de entorno.",
            "Usa HTTPS en todas las conexiones.",
            "Limita quién accede a los datos y haz respaldos.",
            "Revisa la seguridad al menos una vez al año.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="riesgos",
        titulo="Análisis de riesgos",
        articulos="Art. 40",
        descripcion="Debes analizar los riesgos, amenazas y vulnerabilidades de tus tratamientos.",
        pasos=(
            "Lista qué podría salir mal con cada base de datos (robo, pérdida, acceso indebido).",
            "Anota qué medida reduce cada riesgo y revisa la lista cada año.",
        ),
        prioridad=2,
    ),
    Obligacion(
        id="evaluacion_impacto",
        titulo="Evaluación de impacto",
        articulos="Art. 42",
        descripcion="Es obligatoria antes de tratamientos de alto riesgo: perfiles automatizados con "
        "efectos jurídicos, datos sensibles a gran escala o monitoreo de zonas públicas a gran escala.",
        pasos=(
            "Haz una evaluación de impacto antes de empezar ese tratamiento.",
            "Describe el tratamiento, su necesidad, los riesgos y las medidas para reducirlos.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="vulneraciones",
        titulo="Plan para vulneraciones de seguridad",
        articulos="Arts. 43 y 46",
        descripcion="Si hay una vulneración, debes avisar a la Autoridad en máximo 5 días y a las "
        "personas afectadas en máximo 3 días cuando hay riesgo para sus derechos. Un encargado "
        "avisa al responsable en máximo 2 días.",
        pasos=(
            "Escribe un plan corto: quién detecta, quién decide y quién notifica.",
            "Ten lista una plantilla de aviso a la Superintendencia y a las personas afectadas.",
            "Lleva un registro de cada incidente.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="delegado",
        titulo="Delegado de protección de datos",
        articulos="Art. 48",
        descripcion="Es obligatorio en el sector público y cuando haces monitoreo sistemático a gran "
        "escala o tratas datos sensibles a gran escala.",
        pasos=(
            "Designa a un delegado de protección de datos y publica su contacto.",
        ),
        prioridad=1,
    ),
    Obligacion(
        id="encargados",
        titulo="Contratos con proveedores (encargados)",
        articulos="Arts. 34 y 35",
        descripcion="Si un proveedor trata datos por ti (hosting, CRM, nómina, contador), necesitas un "
        "contrato que lo limite a tus instrucciones, le prohíba otros usos y diga qué pasa con los datos al terminar.",
        pasos=(
            "Haz una lista de tus proveedores que ven datos personales.",
            "Firma con cada uno un contrato o anexo de protección de datos.",
            "El contrato debe decir: solo tus instrucciones, confidencialidad, seguridad, y devolver o destruir los datos al terminar.",
        ),
        prioridad=2,
    ),
    Obligacion(
        id="transferencia_internacional",
        titulo="Transferencias internacionales",
        articulos="Arts. 55 a 60",
        descripcion="Enviar datos fuera de Ecuador (por ejemplo, a una nube en otro país) solo se permite "
        "a países con nivel adecuado, con garantías adecuadas, con autorización o en las excepciones de la ley.",
        pasos=(
            "Identifica qué servicios guardan datos fuera de Ecuador.",
            "Revisa que el proveedor ofrezca garantías adecuadas (cláusulas contractuales de protección de datos).",
            "Informa estas transferencias en tu política de privacidad.",
        ),
        prioridad=2,
    ),
    Obligacion(
        id="registro_nacional",
        titulo="Registro Nacional de Protección de Datos",
        articulos="Arts. 47 y 51",
        descripcion="Debes reportar y mantener al día en el Registro Nacional tus bases de datos: fines, "
        "tipos de datos, destinatarios y plazos de conservación.",
        pasos=(
            "Haz un inventario de tus bases de datos (qué datos, para qué, por cuánto tiempo, con quién).",
            "Regístralas en el Registro Nacional de la Superintendencia de Protección de Datos Personales.",
        ),
        prioridad=2,
    ),
    Obligacion(
        id="privacidad_diseno",
        titulo="Privacidad desde el diseño y políticas internas",
        articulos="Arts. 39 y 67",
        descripcion="Tus sistemas deben proteger los datos desde el diseño y por defecto, y debes tener "
        "políticas de protección de datos disponibles. No hacerlo es una infracción leve.",
        pasos=(
            "Recoge solo los datos que de verdad necesitas.",
            "Configura todo por defecto en la opción más privada.",
            "Escribe una política interna corta de protección de datos para tu equipo.",
        ),
        prioridad=2,
    ),
    Obligacion(
        id="conservacion",
        titulo="Plazos de conservación",
        articulos="Art. 10 (principios)",
        descripcion="Los datos se guardan solo el tiempo necesario para su fin y luego se eliminan o anonimizan.",
        pasos=(
            "Define cuánto tiempo guardas cada tipo de dato.",
            "Programa la eliminación o anonimización al vencer ese plazo.",
        ),
        prioridad=2,
    ),
)

POR_ID = {o.id: o for o in OBLIGACIONES}
