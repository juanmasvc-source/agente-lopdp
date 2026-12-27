"""Combina las respuestas y los hallazgos para decidir el estado de cada obligación."""

from dataclasses import dataclass, field

from .cuestionario import POR_ID as PREGUNTAS
from .escaner_codigo import Hallazgo, ResultadoCodigo
from .escaner_documentos import ResultadoDocumentos
from .obligaciones import OBLIGACIONES, Obligacion

CUMPLE = "cumple"
NO_CUMPLE = "no_cumple"
REVISAR = "revisar"
NO_APLICA = "no_aplica"
SIN_INFO = "sin_informacion"

ETIQUETAS = {
    CUMPLE: "✅ Cumple",
    NO_CUMPLE: "❌ No cumple",
    REVISAR: "⚠️ Revisar",
    NO_APLICA: "➖ No aplica",
    SIN_INFO: "❔ Sin información",
}

# obligación -> (preguntas filtro que deciden si aplica, pregunta de control)
MAPA = {
    "base_legal": ((), "base_legal"),
    "consentimiento": ((), "consentimiento"),
    "informacion": ((), "informacion"),
    "derechos": ((), "derechos"),
    "portabilidad": ((), "portabilidad"),
    "datos_sensibles": (("trata_sensibles",), "sensibles_control"),
    "menores": (("trata_menores",), "menores_control"),
    "decisiones_automatizadas": (("usa_automatizadas",), "automatizadas_control"),
    "seguridad": ((), "seguridad"),
    "riesgos": ((), "riesgos"),
    "evaluacion_impacto": (("alto_riesgo",), "evaluacion_impacto"),
    "delegado": (("sector_publico", "alto_riesgo"), "delegado"),
    "vulneraciones": ((), "vulneraciones"),
    "encargados": (("usa_proveedores",), "contratos_proveedores"),
    "transferencia_internacional": (("datos_fuera",), "garantias_transferencia"),
    "registro_nacional": ((), "registro_nacional"),
    "privacidad_diseno": ((), "privacidad_diseno"),
    "conservacion": ((), "conservacion"),
}


@dataclass
class EstadoObligacion:
    obligacion: Obligacion
    estado: str
    motivo: str
    hallazgos: list[Hallazgo] = field(default_factory=list)


@dataclass
class Evaluacion:
    estados: list[EstadoObligacion]
    respuestas: dict[str, str]
    codigo: ResultadoCodigo | None
    documentos: ResultadoDocumentos | None

    def contar(self, estado: str) -> int:
        return sum(1 for e in self.estados if e.estado == estado)

    @property
    def porcentaje(self) -> int | None:
        evaluadas = self.contar(CUMPLE) + self.contar(NO_CUMPLE) + self.contar(REVISAR)
        return round(100 * self.contar(CUMPLE) / evaluadas) if evaluadas else None

    @property
    def veredicto(self) -> str:
        if all(e.estado in (NO_APLICA, SIN_INFO) for e in self.estados):
            if self.respuestas.get("trata_datos") == "no":
                return "La LOPDP casi no te aplica: dices que no tratas datos personales."
            return "No hay información suficiente para evaluar. Responde el cuestionario."
        if self.contar(NO_CUMPLE):
            return "No estás en cumplimiento con la LOPDP."
        if self.contar(REVISAR) or self.contar(SIN_INFO):
            return "Cumplimiento parcial: hay puntos por revisar."
        return "Estás en cumplimiento con lo que revisa este agente."

    def pendientes(self) -> list[EstadoObligacion]:
        orden = {NO_CUMPLE: 0, REVISAR: 1, SIN_INFO: 2}
        lista = [e for e in self.estados if e.estado in orden]
        return sorted(lista, key=lambda e: (orden[e.estado], e.obligacion.prioridad))


def preguntas_forzadas(codigo: ResultadoCodigo | None) -> set[str]:
    """Preguntas filtro que el análisis del código ya responde con "sí"."""
    if codigo is None:
        return set()
    forzadas = set()
    if codigo.trata_datos:
        forzadas.add("trata_datos")
    if codigo.datos_sensibles:
        forzadas.add("trata_sensibles")
    if codigo.servicios_externos:
        forzadas.add("datos_fuera")
    return forzadas


def evaluar(
    respuestas: dict[str, str] | None = None,
    codigo: ResultadoCodigo | None = None,
    documentos: ResultadoDocumentos | None = None,
) -> Evaluacion:
    respuestas = dict(respuestas or {})
    for desconocida in set(respuestas) - set(PREGUNTAS):
        raise ValueError(f"Pregunta desconocida en las respuestas: {desconocida}")
    forzadas = preguntas_forzadas(codigo)
    for f in forzadas:
        respuestas.setdefault(f, "si")

    hallazgos: list[Hallazgo] = []
    if codigo:
        hallazgos += codigo.hallazgos
        if codigo.hay_menores:
            hallazgos.append(Hallazgo(
                "menores", "info",
                "El código menciona menores, estudiantes o representantes legales. Confirma si tratas datos de menores.",
            ))
    if documentos:
        hallazgos += documentos.hallazgos

    no_trata = respuestas.get("trata_datos") == "no" and "trata_datos" not in forzadas
    estados = []
    for ob in OBLIGACIONES:
        propios = [h for h in hallazgos if h.obligacion == ob.id]
        filtros, control = MAPA[ob.id]
        estados.append(_estado(ob, filtros, control, respuestas, forzadas, propios, no_trata, documentos))
    return Evaluacion(estados, respuestas, codigo, documentos)


def _estado(ob, filtros, control, respuestas, forzadas, propios, no_trata, documentos) -> EstadoObligacion:
    severas = [h for h in propios if h.severidad == "alta"]
    medias = [h for h in propios if h.severidad == "media"]
    c = respuestas.get(control)

    if no_trata and not propios:
        return EstadoObligacion(ob, NO_APLICA, "No tratas datos personales.", propios)
    if filtros:
        valores = [respuestas.get(f) for f in filtros]
        forzado = any(f in forzadas for f in filtros)
        if not forzado and not severas and not medias:
            if valores and all(v == "no" for v in valores):
                return EstadoObligacion(ob, NO_APLICA, "Según tus respuestas, no aplica a tu caso.", propios)
            if all(v is None for v in valores) and c is None:
                return EstadoObligacion(ob, SIN_INFO, "Faltan respuestas para saber si aplica.", propios)

    if severas:
        return EstadoObligacion(ob, NO_CUMPLE, "El análisis encontró problemas graves.", propios)
    if c == "no":
        return EstadoObligacion(ob, NO_CUMPLE, "Respondiste que no lo cumples.", propios)
    if medias:
        return EstadoObligacion(ob, REVISAR, "El análisis encontró puntos por mejorar.", propios)
    if c == "no_se":
        return EstadoObligacion(ob, REVISAR, "Respondiste que no sabes.", propios)
    if c is None and filtros and any(f in forzadas for f in filtros):
        return EstadoObligacion(ob, REVISAR, "El análisis del código muestra que te aplica; confirma si lo cumples.", propios)
    if c == "si":
        return EstadoObligacion(ob, CUMPLE, "Respondiste que lo cumples y el análisis no encontró problemas.", propios)
    if documentos:
        tipo = {"informacion": "politica", "encargados": "contrato"}.get(ob.id)
        docs = [d for d in documentos.revisiones if d.tipo == tipo] if tipo else []
        if docs and all(d.cobertura == 1 for d in docs):
            return EstadoObligacion(ob, CUMPLE, "Tus documentos cubren todos los puntos que revisa el agente.", propios)
    return EstadoObligacion(ob, SIN_INFO, "Falta información para evaluarla.", propios)
