import json

from agente_lopdp import cuestionario
from agente_lopdp.cli import main


def test_plantilla(capsys):
    assert main(["--plantilla-respuestas"]) == 0
    datos = json.loads(capsys.readouterr().out)
    assert set(datos) == set(cuestionario.POR_ID)


def test_informe_markdown_con_codigo_y_docs(fixtures, tmp_path):
    salida = tmp_path / "informe.md"
    codigo = main([
        "--codigo", str(fixtures / "proyecto_ejemplo"),
        "--docs", str(fixtures / "docs_ejemplo" / "politica_privacidad_incompleta.md"),
        "--sin-preguntas", "--nombre", "Tienda de prueba", "--salida", str(salida),
    ])
    texto = salida.read_text(encoding="utf-8")
    assert codigo == 1  # hay obligaciones que no cumple
    assert "# Informe de cumplimiento LOPDP: Tienda de prueba" in texto
    assert "Pasos para estar en cumplimiento" in texto
    assert "No es asesoría legal" in texto


def test_informe_json_con_respuestas(tmp_path, capsys):
    archivo = tmp_path / "r.json"
    archivo.write_text(json.dumps({p.id: "sí" for p in cuestionario.PREGUNTAS}), encoding="utf-8")
    assert main(["--respuestas", str(archivo), "--formato", "json"]) == 0
    datos = json.loads(capsys.readouterr().out)
    assert datos["porcentaje"] == 100


def test_respuesta_invalida(tmp_path):
    import pytest

    archivo = tmp_path / "r.json"
    archivo.write_text(json.dumps({"trata_datos": "quizas"}), encoding="utf-8")
    with pytest.raises(SystemExit):
        main(["--respuestas", str(archivo)])


def test_carpeta_inexistente(tmp_path):
    assert main(["--codigo", str(tmp_path / "no_existe"), "--sin-preguntas"]) == 2


def test_la_accion_de_github_usa_opciones_que_existen():
    import re
    from pathlib import Path

    from agente_lopdp.cli import construir_parser

    accion = (Path(__file__).parent.parent / "action.yml").read_text(encoding="utf-8")
    usadas = set(re.findall(r"(--[a-z-]+)", accion))
    existentes = {o for a in construir_parser()._actions for o in a.option_strings}
    assert usadas and usadas <= existentes
