from agente_lopdp.escaner_codigo import escanear


def _mensajes(resultado, obligacion):
    return [h.mensaje for h in resultado.hallazgos if h.obligacion == obligacion]


def test_detecta_datos_personales_y_sensibles(fixtures):
    r = escanear(fixtures / "proyecto_ejemplo")
    assert r.trata_datos
    assert {"cédula / identificación", "correo electrónico", "teléfono"} <= set(r.datos_personales)
    assert "salud" in r.datos_sensibles


def test_detecta_problemas_de_seguridad(fixtures):
    r = escanear(fixtures / "proyecto_ejemplo")
    seguridad = " ".join(_mensajes(r, "seguridad"))
    assert "contraseña escrita en el código" in seguridad
    assert "hash seguro" in seguridad
    assert "HTTPS" in seguridad
    assert "registros (logs)" in seguridad
    assert ".gitignore" in seguridad


def test_detecta_formulario_sin_consentimiento_y_falta_de_politica(fixtures):
    r = escanear(fixtures / "proyecto_ejemplo")
    assert _mensajes(r, "consentimiento")
    assert _mensajes(r, "informacion")
    assert _mensajes(r, "derechos")


def test_detecta_servicios_externos(fixtures):
    r = escanear(fixtures / "proyecto_ejemplo")
    assert "Google Analytics" in r.servicios_externos


def test_proyecto_bueno_sin_problemas_graves(fixtures):
    r = escanear(fixtures / "proyecto_bueno")
    assert r.trata_datos
    graves = [h for h in r.hallazgos if h.severidad == "alta"]
    assert graves == []
    assert not _mensajes(r, "consentimiento")
    assert not _mensajes(r, "derechos")
    assert not _mensajes(r, "portabilidad")


def test_carpeta_sin_datos(tmp_path):
    (tmp_path / "suma.py").write_text("def suma(a, b):\n    return a + b\n")
    r = escanear(tmp_path)
    assert not r.trata_datos
    assert r.hallazgos == []


def test_ignora_node_modules(tmp_path):
    carpeta = tmp_path / "node_modules" / "lib"
    carpeta.mkdir(parents=True)
    (carpeta / "x.js").write_text('const password = "secreto123";\n')
    r = escanear(tmp_path)
    assert r.archivos_revisados == 0
    assert r.hallazgos == []


def test_salta_pruebas_y_ejemplos(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text('password = "secreto123"\n')
    (tmp_path / "s3.py").write_text('KEY = "AKIAIOSFODNN7EXAMPLE"\nURL = "http://api.example.com"\n')
    r = escanear(tmp_path)
    assert r.hallazgos == []
    r = escanear(tmp_path, incluir_pruebas=True)
    assert any("contraseña" in h.mensaje for h in r.hallazgos)


def test_traducciones_no_cuentan_como_datos(tmp_path):
    (tmp_path / "messages").mkdir()
    (tmp_path / "messages" / "es.json").write_text('{"cat": "Salud y religión"}\n')
    r = escanear(tmp_path)
    assert not r.datos_sensibles
