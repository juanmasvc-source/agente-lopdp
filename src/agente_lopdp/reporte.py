"""Genera el informe en Markdown o JSON."""

import json
from datetime import date

from .cuestionario import POR_ID as PREGUNTAS
from .motor import ETIQUETAS, NO_CUMPLE, REVISAR, Evaluacion

AVISO = (
    "Este informe es una guía automática basada en la Ley Orgánica de Protección de Datos "
    "Personales del Ecuador. No es asesoría legal. Para decisiones importantes, consulta a un "
    "abogado o a la Superintendencia de Protección de Datos Personales."
)
TEXTO_RESPUESTA = {"si": "Sí", "no": "No", "no_se": "No sé"}


def markdown(ev: Evaluacion, nombre: str = "tu negocio") -> str:
    l: list[str] = []
    l.append(f"# Informe de cumplimiento LOPDP: {nombre}")
    l.append("")
    l.append(f"Fecha: {date.today().isoformat()}")
    l.append("")
    l.append(f"> {AVISO}")
    l.append("")
    l.append("## Resultado")
    l.append("")
    l.append(f"**{ev.veredicto}**")
    if ev.porcentaje is not None:
        l.append("")
        l.append(f"Cumplimiento estimado: **{ev.porcentaje}%** de las obligaciones que te aplican.")
    l.append("")
    l.append("| Obligación | Artículos | Estado |")
    l.append("|---|---|---|")
    for e in ev.estados:
        l.append(f"| {e.obligacion.titulo} | {e.obligacion.articulos} | {ETIQUETAS[e.estado]} |")
    l.append("")

    pendientes = ev.pendientes()
    if pendientes:
        l.append("## Pasos para estar en cumplimiento")
        l.append("")
        l.append("Empieza por arriba: están ordenados por urgencia.")
        l.append("")
        for n, e in enumerate(pendientes, start=1):
            ob = e.obligacion
            l.append(f"### {n}. {ob.titulo} ({ob.articulos}) — {ETIQUETAS[e.estado]}")
            l.append("")
            l.append(ob.descripcion)
            l.append("")
            l.append(f"Por qué: {e.motivo}")
            l.append("")
            if e.hallazgos:
                l.append("Lo que encontró el agente:")
                l.append("")
                for h in e.hallazgos[:10]:
                    donde = f" (`{h.ubicacion()}`)" if h.ubicacion() else ""
                    l.append(f"- {h.mensaje}{donde}")
                if len(e.hallazgos) > 10:
                    l.append(f"- … y {len(e.hallazgos) - 10} más.")
                l.append("")
            if e.estado in (NO_CUMPLE, REVISAR) or not e.hallazgos:
                l.append("Qué hacer:")
                l.append("")
                for paso in ob.pasos:
                    l.append(f"1. {paso}")
                l.append("")

    if ev.codigo:
        c = ev.codigo
        l.append("## Datos que encontró el agente en tu código")
        l.append("")
        l.append(f"Archivos revisados: {c.archivos_revisados}.")
        l.append("")
        if c.datos_personales:
            l.append("Datos personales: " + ", ".join(sorted(c.datos_personales)) + ".")
            l.append("")
        if c.datos_sensibles:
            l.append("Datos sensibles: " + ", ".join(sorted(c.datos_sensibles)) + ".")
            l.append("")
        if c.servicios_externos:
            l.append("Servicios externos: " + ", ".join(sorted(c.servicios_externos)) + ".")
            l.append("")
        if not c.trata_datos:
            l.append("No encontró campos de datos personales.")
            l.append("")

    if ev.documentos and (ev.documentos.revisiones or ev.documentos.sin_leer):
        l.append("## Documentos revisados")
        l.append("")
        for d in ev.documentos.revisiones:
            tipo = "Política de privacidad" if d.tipo == "politica" else "Contrato con proveedor"
            l.append(f"- **{d.archivo}** ({tipo}): cubre {len(d.presentes)} de "
                     f"{len(d.presentes) + len(d.faltantes)} puntos.")
        for nombre in ev.documentos.sin_leer:
            l.append(f"- **{nombre}**: no se pudo leer (si es PDF, instala `pdftotext`).")
        l.append("")

    if ev.respuestas:
        l.append("## Tus respuestas")
        l.append("")
        for pid, valor in ev.respuestas.items():
            l.append(f"- {PREGUNTAS[pid].texto} **{TEXTO_RESPUESTA[valor]}**")
        l.append("")
    return "\n".join(l)


def como_json(ev: Evaluacion) -> str:
    datos = {
        "veredicto": ev.veredicto,
        "porcentaje": ev.porcentaje,
        "obligaciones": [
            {
                "id": e.obligacion.id,
                "titulo": e.obligacion.titulo,
                "articulos": e.obligacion.articulos,
                "estado": e.estado,
                "motivo": e.motivo,
                "hallazgos": [
                    {"severidad": h.severidad, "mensaje": h.mensaje, "ubicacion": h.ubicacion()}
                    for h in e.hallazgos
                ],
                "pasos": list(e.obligacion.pasos) if e.estado in (NO_CUMPLE, REVISAR) else [],
            }
            for e in ev.estados
        ],
        "respuestas": ev.respuestas,
        "aviso": AVISO,
    }
    return json.dumps(datos, ensure_ascii=False, indent=2)
