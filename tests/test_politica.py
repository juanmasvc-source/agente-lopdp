from agente_lopdp.cli import main
from agente_lopdp.escaner_codigo import escanear
from agente_lopdp.escaner_documentos import revisar
from agente_lopdp.politica import generar


def test_politica_con_lo_que_encontro_el_codigo(fixtures):
    codigo = escanear(fixtures / "proyecto_ejemplo")
    texto = generar("Tienda Prueba", {"trata_datos": "si"}, codigo)
    assert texto.startswith("# Política de privacidad de Tienda Prueba")
    assert "cédula / identificación" in texto
    assert "salud" in texto  # datos sensibles encontrados
    assert "Google Analytics" in texto  # transferencia internacional
    assert "Superintendencia de Protección de Datos Personales" in texto


def test_politica_generada_cubre_el_art_12(tmp_path):
    # La política que genera el agente debe pasar su propia revisión de documentos.
    ruta = tmp_path / "politica_privacidad.md"
    ruta.write_text(generar("Mi Negocio", {"datos_fuera": "si"}), encoding="utf-8")
    (politica,) = revisar([ruta]).politicas()
    assert politica.faltantes == []


def test_delegado_solo_cuando_aplica():
    assert "delegado" not in generar("X", {"sector_publico": "no", "alto_riesgo": "no"})
    assert "delegado de protección de datos" in generar("X", {"sector_publico": "si"})


def test_cli_genera_politica(fixtures, tmp_path):
    destino = tmp_path / "politica.md"
    main(["--codigo", str(fixtures / "proyecto_ejemplo"), "--sin-preguntas", "--nombre", "Tienda",
          "--generar-politica", str(destino), "--salida", str(tmp_path / "informe.md")])
    assert "Política de privacidad de Tienda" in destino.read_text(encoding="utf-8")
