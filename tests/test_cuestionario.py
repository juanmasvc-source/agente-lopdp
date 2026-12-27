from agente_lopdp import cuestionario


def test_normalizar():
    assert cuestionario.normalizar("Sí") == "si"
    assert cuestionario.normalizar("NO") == "no"
    assert cuestionario.normalizar("no sé") == "no_se"
    assert cuestionario.normalizar("tal vez") is None


def test_preguntar_salta_dependientes():
    # Responde "no" a todo: tras "trata_datos = no" no debe hacer más preguntas.
    hechas = []

    def entrada(texto):
        hechas.append(texto)
        return "no"

    respuestas = cuestionario.preguntar(entrada=entrada, salida=lambda *_: None)
    assert respuestas == {"trata_datos": "no"}
    assert len(hechas) == 1


def test_preguntar_repite_si_respuesta_invalida():
    valores = iter(["quizas", "si"] + ["si"] * 100)
    respuestas = cuestionario.preguntar(entrada=lambda _: next(valores), salida=lambda *_: None)
    assert respuestas["trata_datos"] == "si"
    assert "delegado" in respuestas  # se pregunta porque sector_publico/alto_riesgo son "si"


def test_forzadas_no_se_preguntan():
    hechas = []
    respuestas = cuestionario.preguntar(
        entrada=lambda t: hechas.append(t) or "si", salida=lambda *_: None, forzadas={"trata_datos"}
    )
    assert respuestas["trata_datos"] == "si"
    assert not any("recoge o guarda datos personales" in t for t in hechas)
