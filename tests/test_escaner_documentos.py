import zipfile

from agente_lopdp.escaner_documentos import revisar


def test_politica_completa_cubre_todo(fixtures):
    r = revisar([fixtures / "docs_ejemplo" / "politica_privacidad_completa.md"])
    (politica,) = r.politicas()
    assert politica.faltantes == []
    assert politica.cobertura == 1


def test_politica_incompleta_reporta_faltantes(fixtures):
    r = revisar([fixtures / "docs_ejemplo" / "politica_privacidad_incompleta.md"])
    (politica,) = r.politicas()
    assert "Plazo de conservación" in politica.faltantes
    assert "Reclamo ante la Autoridad" in politica.faltantes
    assert all(h.obligacion == "informacion" for h in r.hallazgos)


def test_contrato_de_encargado(fixtures):
    r = revisar([fixtures / "docs_ejemplo" / "contrato_encargado.md"])
    (contrato,) = r.contratos()
    assert contrato.faltantes == []


def test_carpeta_completa(fixtures):
    r = revisar([fixtures / "docs_ejemplo"])
    assert len(r.politicas()) == 2
    assert len(r.contratos()) == 1


def test_lee_docx(tmp_path):
    ruta = tmp_path / "politica_de_privacidad.docx"
    xml = (
        '<w:document><w:body><w:p><w:r><w:t>Finalidad: facturar. Conservamos los datos 5 años.'
        "</w:t></w:r></w:p></w:body></w:document>"
    )
    with zipfile.ZipFile(ruta, "w") as z:
        z.writestr("word/document.xml", xml)
    r = revisar([ruta])
    (politica,) = r.politicas()
    assert "Fines del tratamiento" in politica.presentes
    assert "Plazo de conservación" in politica.presentes


def test_ignora_documentos_no_legales(tmp_path):
    (tmp_path / "receta.md").write_text("Mezclar harina y agua.")
    assert revisar([tmp_path]).revisiones == []
