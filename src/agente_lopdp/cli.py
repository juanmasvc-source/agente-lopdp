"""Línea de comandos del Agente LOPDP."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__, cuestionario, escaner_codigo, escaner_documentos, motor, politica, reporte


def _plantilla() -> str:
    datos = {p.id: "no_se" for p in cuestionario.PREGUNTAS}
    return json.dumps(datos, ensure_ascii=False, indent=2)


def _leer_respuestas(ruta: str) -> dict[str, str]:
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    respuestas = {}
    for clave, valor in datos.items():
        if clave not in cuestionario.POR_ID:
            raise SystemExit(f"Pregunta desconocida en {ruta}: {clave}")
        normal = cuestionario.normalizar(str(valor))
        if normal is None:
            raise SystemExit(f"Respuesta no válida para {clave}: {valor!r} (usa si, no o no_se)")
        respuestas[clave] = normal
    return respuestas


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="agente-lopdp",
        description="Revisa si tu negocio cumple la Ley Orgánica de Protección de Datos Personales (Ecuador).",
    )
    p.add_argument("--codigo", metavar="CARPETA", help="Carpeta con el código fuente a revisar.")
    p.add_argument("--incluir-pruebas", action="store_true",
                   help="Revisar también las carpetas de pruebas (tests/), que se saltan por defecto.")
    p.add_argument("--docs", metavar="RUTA", nargs="+", default=[],
                   help="Documentos o carpetas: política de privacidad, contratos con proveedores.")
    p.add_argument("--respuestas", metavar="ARCHIVO.json",
                   help="Respuestas del cuestionario en JSON (sin preguntar en la terminal).")
    p.add_argument("--sin-preguntas", action="store_true",
                   help="No hacer preguntas: evaluar solo con el código y los documentos.")
    p.add_argument("--plantilla-respuestas", action="store_true",
                   help="Imprimir una plantilla JSON de respuestas y salir.")
    p.add_argument("--nombre", default="tu negocio", help="Nombre del negocio para el informe.")
    p.add_argument("--formato", choices=("markdown", "json"), default="markdown")
    p.add_argument("--salida", metavar="ARCHIVO", help="Guardar el informe en un archivo.")
    p.add_argument("--generar-politica", metavar="ARCHIVO.md",
                   help="Además del informe, escribir un borrador de política de privacidad para tu negocio.")
    p.add_argument("--version", action="version", version=f"agente-lopdp {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    if args.plantilla_respuestas:
        print(_plantilla())
        return 0

    codigo = None
    if args.codigo:
        if not Path(args.codigo).is_dir():
            print(f"No existe la carpeta: {args.codigo}", file=sys.stderr)
            return 2
        codigo = escaner_codigo.escanear(args.codigo, incluir_pruebas=args.incluir_pruebas)
    documentos = escaner_documentos.revisar(args.docs) if args.docs else None

    if args.respuestas:
        respuestas = _leer_respuestas(args.respuestas)
    elif args.sin_preguntas or not sys.stdin.isatty():
        respuestas = {}
    else:
        print("Agente LOPDP: te haré unas preguntas sobre cómo manejas los datos.\n")
        respuestas = cuestionario.preguntar(forzadas=motor.preguntas_forzadas(codigo))

    evaluacion = motor.evaluar(respuestas, codigo, documentos)
    if args.generar_politica:
        Path(args.generar_politica).write_text(politica.generar(args.nombre, evaluacion.respuestas, codigo), encoding="utf-8")
        print(f"Borrador de política de privacidad guardado en {args.generar_politica}")
    texto = reporte.como_json(evaluacion) if args.formato == "json" else reporte.markdown(evaluacion, args.nombre)
    if args.salida:
        Path(args.salida).write_text(texto, encoding="utf-8")
        print(f"Informe guardado en {args.salida}")
        print(evaluacion.veredicto)
    else:
        print(texto)
    return 1 if evaluacion.contar(motor.NO_CUMPLE) else 0


if __name__ == "__main__":
    raise SystemExit(main())
