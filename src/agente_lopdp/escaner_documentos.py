"""Revisa documentos legales (política de privacidad, contratos con proveedores).

Lee .md, .txt, .html, .docx y .pdf (el PDF necesita `pdftotext` instalado).
Busca, con palabras clave, que el texto cubra lo que pide la LOPDP.
"""

import re
import shutil
import subprocess
import unicodedata
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from .escaner_codigo import Hallazgo

EXTENSIONES_DOC = {".md", ".txt", ".html", ".htm", ".docx", ".pdf"}

# Lo que debe informar una política de privacidad (Art. 12). Cada elemento se cumple si
# aparece alguna de sus expresiones.
ELEMENTOS_POLITICA = {
    "Identidad y contacto del responsable": [r"responsable del tratamiento", r"\bresponsable\b.*(correo|contacto|direccion)", r"razon social", r"\bruc\b"],
    "Fines del tratamiento": [r"finalidad", r"\bfines\b", r"para que (usamos|utilizamos)", r"proposito"],
    "Base legal": [r"base (legal|juridica|de legitimacion)", r"legitimacion", r"consentimiento", r"interes legitimo", r"obligacion legal"],
    "Tipos de datos que se recogen": [r"(datos|informacion) (que )?(recogemos|recopilamos|tratamos|solicitamos)", r"categorias de datos", r"tipos de datos"],
    "Plazo de conservación": [r"conserva(mos|cion|remos)", r"plazo", r"tiempo (que )?(guardamos|mantenemos|almacenamos)", r"retencion"],
    "Destinatarios o terceros": [r"destinatario", r"terceros", r"compart(imos|ir|e)", r"proveedores", r"encargados?"],
    "Transferencias internacionales": [r"transferencia(s)? internacional", r"fuera (del pais|de ecuador)", r"otros paises", r"\bextranjero\b"],
    "Derechos del titular": [r"acceso", r"rectificacion", r"eliminacion|supresion", r"oposicion"],
    "Cómo ejercer los derechos": [r"(ejercer|solicitar|enviar|envie|escriba).{0,80}(correo|formulario|escrito|@)", r"@[\w-]+\.\w+"],
    "Retirar el consentimiento": [r"(retirar|revocar).{0,40}consentimiento"],
    "Portabilidad": [r"portabilidad"],
    "Reclamo ante la Autoridad": [r"superintendencia de proteccion de datos", r"autoridad de proteccion de datos", r"\breclamo\b|\bqueja\b|\bdenuncia\b"],
    "Consecuencias de no entregar los datos": [r"(consecuencias?|si no (nos )?(entregas?|proporcionas?|facilitas?))"],
}

ELEMENTOS_CONTRATO = {
    "Solo según instrucciones del responsable": [r"instrucciones"],
    "Prohibición de usar los datos para otros fines": [r"(otros?|distint[oa]s?) fines", r"finalidad distinta", r"no podra (utilizar|usar)"],
    "Confidencialidad": [r"confidencialidad", r"confidencial"],
    "Medidas de seguridad": [r"medidas de seguridad", r"seguridad de (la informacion|los datos)"],
    "Devolución o destrucción al terminar": [r"devol(ver|ucion)|destru(ir|ccion)|eliminar.{0,40}(termin|finaliz)"],
    "Aviso de vulneraciones al responsable": [r"vulneracion|incidente|brecha"],
}

NOMBRE_POLITICA = re.compile(r"privacidad|privacy|aviso|proteccion|datos[_ -]?personales|lopdp", re.I)
NOMBRE_CONTRATO = re.compile(r"contrato|encargo|encargado|acuerdo|anexo|dpa\b|proveedor", re.I)


def _sin_tildes(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def leer_texto(ruta: Path) -> str:
    sufijo = ruta.suffix.lower()
    if sufijo == ".docx":
        try:
            with zipfile.ZipFile(ruta) as z:
                xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
        except (zipfile.BadZipFile, KeyError, OSError):
            return ""
        return re.sub(r"<[^>]+>", " ", xml.replace("</w:p>", "\n"))
    if sufijo == ".pdf":
        if not shutil.which("pdftotext"):
            return ""
        try:
            salida = subprocess.run(
                ["pdftotext", "-layout", str(ruta), "-"], capture_output=True, timeout=60, check=False
            )
        except (OSError, subprocess.TimeoutExpired):
            return ""
        return salida.stdout.decode("utf-8", errors="ignore")
    texto = ruta.read_text(encoding="utf-8", errors="ignore")
    if sufijo in (".html", ".htm"):
        texto = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", texto, flags=re.I)
        texto = re.sub(r"<[^>]+>", " ", texto)
    return texto


def revisar_elementos(texto: str, elementos: dict[str, list[str]]) -> tuple[list[str], list[str]]:
    plano = _sin_tildes(texto)
    presentes, faltantes = [], []
    for nombre, patrones in elementos.items():
        (presentes if any(re.search(p, plano) for p in patrones) else faltantes).append(nombre)
    return presentes, faltantes


@dataclass
class RevisionDocumento:
    archivo: str
    tipo: str  # "politica" o "contrato"
    presentes: list[str] = field(default_factory=list)
    faltantes: list[str] = field(default_factory=list)

    @property
    def cobertura(self) -> float:
        total = len(self.presentes) + len(self.faltantes)
        return len(self.presentes) / total if total else 0.0


@dataclass
class ResultadoDocumentos:
    revisiones: list[RevisionDocumento] = field(default_factory=list)
    hallazgos: list[Hallazgo] = field(default_factory=list)
    sin_leer: list[str] = field(default_factory=list)

    def politicas(self) -> list[RevisionDocumento]:
        return [r for r in self.revisiones if r.tipo == "politica"]

    def contratos(self) -> list[RevisionDocumento]:
        return [r for r in self.revisiones if r.tipo == "contrato"]


def _clasificar(ruta: Path, texto: str) -> str | None:
    """Decide si el documento es una política de privacidad o un contrato con un proveedor."""
    if NOMBRE_POLITICA.search(ruta.stem):
        return "politica"
    if NOMBRE_CONTRATO.search(ruta.stem):
        return "contrato"
    plano = _sin_tildes(texto[:5000])
    if re.search(r"politica de privacidad|aviso de privacidad", plano):
        return "politica"
    if re.search(r"contrato de encargo|encargado del tratamiento|acuerdo de tratamiento", plano):
        return "contrato"
    if re.search(r"proteccion de datos personales", plano):
        return "politica"
    return None


def revisar(rutas: list[str | Path]) -> ResultadoDocumentos:
    resultado = ResultadoDocumentos()
    archivos: list[Path] = []
    for ruta in map(Path, rutas):
        if ruta.is_dir():
            archivos += sorted(p for p in ruta.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSIONES_DOC)
        elif ruta.is_file():
            archivos.append(ruta)

    for archivo in archivos:
        texto = leer_texto(archivo)
        if not texto.strip():
            resultado.sin_leer.append(archivo.name)
            continue
        tipo = _clasificar(archivo, texto)
        if tipo is None:
            continue
        elementos = ELEMENTOS_POLITICA if tipo == "politica" else ELEMENTOS_CONTRATO
        presentes, faltantes = revisar_elementos(texto, elementos)
        resultado.revisiones.append(RevisionDocumento(archivo.name, tipo, presentes, faltantes))
        obligacion = "informacion" if tipo == "politica" else "encargados"
        for falta in faltantes:
            resultado.hallazgos.append(Hallazgo(
                obligacion, "media",
                f"Al documento le falta: {falta}.",
                archivo.name,
            ))
    return resultado
