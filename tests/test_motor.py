from agente_lopdp import motor
from agente_lopdp.cuestionario import PREGUNTAS
from agente_lopdp.escaner_codigo import escanear
from agente_lopdp.escaner_documentos import revisar
from agente_lopdp.obligaciones import OBLIGACIONES


def _estado(ev, ob_id):
    return next(e.estado for e in ev.estados if e.obligacion.id == ob_id)


def test_todo_si_cumple():
    respuestas = {p.id: "si" for p in PREGUNTAS}
    ev = motor.evaluar(respuestas)
    assert ev.contar(motor.CUMPLE) == len(OBLIGACIONES)
    assert ev.porcentaje == 100
    assert "en cumplimiento" in ev.veredicto


def test_no_trata_datos_no_aplica():
    ev = motor.evaluar({"trata_datos": "no"})
    assert all(e.estado == motor.NO_APLICA for e in ev.estados)
    assert "casi no te aplica" in ev.veredicto


def test_filtros_en_no_no_aplican():
    respuestas = {p.id: "si" for p in PREGUNTAS}
    respuestas.update(trata_sensibles="no", trata_menores="no", sector_publico="no", alto_riesgo="no")
    for control in ("sensibles_control", "menores_control", "delegado", "evaluacion_impacto"):
        respuestas.pop(control)
    ev = motor.evaluar(respuestas)
    for ob in ("datos_sensibles", "menores", "delegado", "evaluacion_impacto"):
        assert _estado(ev, ob) == motor.NO_APLICA


def test_respuesta_no_es_no_cumple_y_no_se_es_revisar():
    ev = motor.evaluar({"trata_datos": "si", "seguridad": "no", "derechos": "no_se"})
    assert _estado(ev, "seguridad") == motor.NO_CUMPLE
    assert _estado(ev, "derechos") == motor.REVISAR
    assert ev.pendientes()[0].estado == motor.NO_CUMPLE


def test_hallazgo_grave_gana_a_un_si(fixtures):
    codigo = escanear(fixtures / "proyecto_ejemplo")
    ev = motor.evaluar({"trata_datos": "si", "seguridad": "si"}, codigo)
    assert _estado(ev, "seguridad") == motor.NO_CUMPLE


def test_codigo_fuerza_filtros(fixtures):
    codigo = escanear(fixtures / "proyecto_ejemplo")
    ev = motor.evaluar({"trata_datos": "no", "trata_sensibles": "no"}, codigo)
    # El código muestra datos de salud: aunque digan que no, debe revisarse.
    assert _estado(ev, "datos_sensibles") == motor.REVISAR
    assert _estado(ev, "transferencia_internacional") == motor.REVISAR


def test_documentos_completos_bastan_para_informacion(fixtures):
    docs = revisar([fixtures / "docs_ejemplo" / "politica_privacidad_completa.md"])
    ev = motor.evaluar({"trata_datos": "si"}, documentos=docs)
    assert _estado(ev, "informacion") == motor.CUMPLE


def test_pregunta_desconocida():
    import pytest

    with pytest.raises(ValueError):
        motor.evaluar({"inventada": "si"})


def test_cada_obligacion_tiene_mapa_y_preguntas():
    ids_preguntas = {p.id for p in PREGUNTAS}
    for ob in OBLIGACIONES:
        filtros, control = motor.MAPA[ob.id]
        assert control in ids_preguntas
        assert set(filtros) <= ids_preguntas
        assert ob.pasos
