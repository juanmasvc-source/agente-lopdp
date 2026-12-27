"""Escáner del código fuente: busca señales de tratamiento de datos personales y riesgos.

No ejecuta el código ni lo envía a ningún lado: solo lee los archivos de texto.
"""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

CARPETAS_IGNORADAS = {
    ".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
    ".next", ".nuxt", "target", "vendor", ".idea", ".vscode", "coverage", ".pytest_cache",
}
EXTENSIONES = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".php", ".rb", ".go", ".rs", ".cs",
    ".sql", ".prisma", ".html", ".htm", ".vue", ".svelte", ".dart", ".swift", ".json",
    ".yaml", ".yml", ".env", ".ini", ".toml", ".cfg", ".properties", ".xml", ".graphql",
}
TAMANO_MAXIMO = 1_000_000  # bytes

# Tipos de datos personales, buscados en nombres de campos, columnas y variables.
DATOS_PERSONALES = {
    "cédula / identificación": r"c[eé]dula|\bci_|\bdni\b|\bruc\b|pasaporte|passport|national_?id",
    "correo electrónico": r"\b(e?mail|correo)\b|e?mail_|_e?mail\b|correo_|_correo\b",
    "teléfono": r"tel[eé]fono|celular|\bphone|\bmovil\b|whatsapp",
    "dirección": r"direcci[oó]n|\baddress|domicilio",
    "fecha de nacimiento": r"fecha_?nacimiento|birth_?date|\bdob\b|birthday",
    "nombre completo": r"\bnombres?_?completos?\b|full_?name|\bapellidos?\b|last_?name|first_?name",
    "datos financieros": r"\bsalario\b|\bsueldo\b|salary|tarjeta_?credito|credit_?card|\biban\b|cuenta_?bancaria|bank_?account",
    "ubicación": r"\blatitud\b|\blongitud\b|\blatitude\b|\blongitude\b|geolocali[sz]a|\bgps\b",
}
DATOS_SENSIBLES = {
    "salud": r"\bsalud\b|diagn[oó]stico|diagnosis|enfermedad|disease|medical|m[eé]dic[oa]|historia_?cl[ií]nica|alergia|tipo_?sangre|blood_?type",
    "etnia": r"\betnia\b|ethnicity|\braza\b",
    "religión": r"religi[oó]n|religion",
    "orientación sexual": r"orientaci[oó]n_?sexual|sexual_?orientation",
    "biométricos": r"biom[eé]tric|huella_?dactilar|fingerprint|face_?id|reconocimiento_?facial|facial_?recognition",
    "discapacidad": r"discapacidad|disability",
    "afiliación política": r"afiliaci[oó]n_?pol[ií]tica|political",
}
DATOS_MENORES = r"\bmenor(es)?_?de_?edad\b|\bminor\b|representante_?legal|\bestudiante\b|\balumno\b|\bchild(ren)?\b|\bni[nñ]os?\b"

SERVICIOS_EXTERNOS = {
    "Google Analytics": r"google-analytics\.com|googletagmanager\.com|\bgtag\(",
    "Meta (Facebook) Pixel": r"connect\.facebook\.net|\bfbq\(",
    "Hotjar": r"hotjar",
    "Mixpanel": r"mixpanel",
    "Segment": r"segment\.(com|io)|analytics\.js",
    "Firebase": r"firebase",
    "Amazon Web Services": r"aws-sdk|boto3|amazonaws\.com",
    "Sentry": r"sentry",
    "Mailchimp": r"mailchimp",
    "SendGrid": r"sendgrid",
    "Stripe": r"stripe",
    "OpenAI": r"api\.openai\.com|\bopenai\b",
    "Anthropic": r"api\.anthropic\.com|\banthropic\b",
    "Supabase": r"supabase",
    "Twilio": r"twilio",
}

SECRETOS = {
    "una clave de AWS": r"AKIA[0-9A-Z]{16}",
    "una clave privada": r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
    "una clave de API": r"\b(sk|pk)_(live|test)_[0-9a-zA-Z]{16,}|\bsk-[A-Za-z0-9_-]{20,}",
    "una contraseña": r"(password|passwd|contrase[nñ]a|pwd|secret)\s*[:=]\s*['\"][^'\"\s]{4,}['\"]",
}
HASH_CONTRASENAS = r"bcrypt|argon2|scrypt|pbkdf2|password_hash\(|make_password|generate_password_hash|passlib|hashpw|PasswordHasher|BCryptPasswordEncoder"
CAMPO_CONTRASENA = r"\b(password|contrase[nñ]a|clave|passwd)\b"
LOGS = r"(console\.(log|info|debug)|print\(|logger\.\w+\(|logging\.\w+\(|System\.out\.print|error_log\()"
HTTP_INSEGURO = r"(?:^|(?<=[\s'\"(=<\[`]))http://(?!localhost|127\.0\.0\.1|0\.0\.0\.0|www\.w3\.org|schemas\.|json-schema\.org)[\w-]+(\.[\w-]+)+"
HOSTS_DE_PRUEBA = r"example|\.test\b|\.local\b|\.internal\b|\.invalid\b|\.localhost\b"
ES_PRUEBA = re.compile(r"(^|/)(tests?|__tests__|spec|specs|fixtures|e2e|mocks?|__mocks__)/|(^|/)test_[^/]*$|_test\.\w+$|\.(test|spec)\.\w+$", re.I)
ES_TRADUCCION = re.compile(r"(^|/)(messages|locales?|i18n|lang|translations?)/", re.I)
FORMULARIO_DATOS = r"<input[^>]+type=['\"]?(email|tel)|<input[^>]+name=['\"]?(email|correo|telefono|cedula|phone)"
CASILLA_CONSENTIMIENTO = r"type=['\"]?checkbox[\s\S]{0,400}?(acepto|consiento|consentimiento|privacidad|privacy|t[eé]rminos)"
ELIMINAR_CUENTA = r"(delete|eliminar|borrar|remove|destroy)_?(account|cuenta|user|usuario|perfil|profile|my_?data|mis_?datos)|deleteUser|deleteAccount|eliminarUsuario|eliminarCuenta"
EXPORTAR_DATOS = r"(export|exportar|descargar|download)_?(my_?)?(data|datos)|exportUserData|portabilidad"
POLITICA_PRIVACIDAD = r"privacidad|privacy|aviso_?legal|proteccion_?de_?datos|protecci[oó]n de datos"


def _compilar(d: dict[str, str]) -> dict[str, re.Pattern]:
    return {k: re.compile(v, re.I) for k, v in d.items()}


_PERSONALES = _compilar(DATOS_PERSONALES)
_SENSIBLES = _compilar(DATOS_SENSIBLES)
_SERVICIOS = _compilar(SERVICIOS_EXTERNOS)
_SECRETOS = _compilar(SECRETOS)
_MENORES = re.compile(DATOS_MENORES, re.I)
_CAMPO_CONTRASENA = re.compile(CAMPO_CONTRASENA, re.I)
_LOGS = re.compile(LOGS)
_HTTP = re.compile(HTTP_INSEGURO)  # sensible a mayúsculas: las URL reales van en minúsculas
_HOSTS_DE_PRUEBA = re.compile(HOSTS_DE_PRUEBA, re.I)

_COMENTARIO = re.compile(r"^\s*(//|#|\*|/\*|--|<!--)")
EXTENSIONES_CODIGO = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt", ".php", ".rb", ".go", ".rs", ".cs",
    ".sql", ".prisma", ".html", ".htm", ".vue", ".svelte", ".dart", ".swift", ".graphql",
}


def _como_dato(patron: re.Pattern, linea: str) -> bool:
    """El término aparece como nombre de dato, no dentro de una ruta o URL."""
    for m in patron.finditer(linea):
        antes = linea[m.start() - 1] if m.start() else " "
        despues = linea[m.end()] if m.end() < len(linea) else " "
        if antes not in "/-." and despues not in "/-":
            return True
    return False


@dataclass
class Hallazgo:
    obligacion: str
    severidad: str  # "alta", "media", "info"
    mensaje: str
    archivo: str = ""
    linea: int = 0

    def ubicacion(self) -> str:
        if not self.archivo:
            return ""
        return f"{self.archivo}:{self.linea}" if self.linea else self.archivo


@dataclass
class ResultadoCodigo:
    archivos_revisados: int = 0
    datos_personales: dict[str, list[str]] = field(default_factory=dict)
    datos_sensibles: dict[str, list[str]] = field(default_factory=dict)
    servicios_externos: dict[str, list[str]] = field(default_factory=dict)
    hallazgos: list[Hallazgo] = field(default_factory=list)
    hay_menores: bool = False

    @property
    def trata_datos(self) -> bool:
        return bool(self.datos_personales or self.datos_sensibles)


def _archivos(raiz: Path):
    for carpeta, subcarpetas, archivos in os.walk(raiz):
        subcarpetas[:] = [c for c in subcarpetas if c not in CARPETAS_IGNORADAS]
        for nombre in archivos:
            ruta = Path(carpeta) / nombre
            if ruta.suffix.lower() in EXTENSIONES or nombre.startswith(".env"):
                try:
                    if ruta.stat().st_size <= TAMANO_MAXIMO:
                        yield ruta
                except OSError:
                    continue


def _agregar(diccionario: dict[str, list[str]], clave: str, ubicacion: str, maximo: int = 5) -> None:
    lista = diccionario.setdefault(clave, [])
    if len(lista) < maximo and ubicacion not in lista:
        lista.append(ubicacion)


def _en_gitignore(raiz: Path, nombre: str) -> bool:
    gitignore = raiz / ".gitignore"
    if not gitignore.exists():
        return False
    for linea in gitignore.read_text(encoding="utf-8", errors="ignore").splitlines():
        patron = linea.strip()
        if patron and not patron.startswith("#") and patron.rstrip("/*") in (nombre, ".env*", ".env.*", "*.env", ".env"):
            return True
    return False


def escanear(raiz: str | Path, incluir_pruebas: bool = False) -> ResultadoCodigo:
    """Revisa una carpeta de código.

    Por defecto salta las pruebas automatizadas (carpetas tests/, archivos test_*), porque
    suelen tener datos y claves de ejemplo que no son reales.
    """
    raiz = Path(raiz)
    r = ResultadoCodigo()
    hay_campo_contrasena = None
    hay_hash = False
    hay_politica = False
    hay_eliminar = False
    hay_exportar = False
    formularios_sin_casilla: list[str] = []
    pii_regex = re.compile("|".join(f"(?:{p})" for p in DATOS_PERSONALES.values()), re.I)

    for ruta in _archivos(raiz):
        relativa = ruta.relative_to(raiz).as_posix()
        if not incluir_pruebas and ES_PRUEBA.search(relativa):
            continue
        es_traduccion = bool(ES_TRADUCCION.search(relativa))
        if re.search(POLITICA_PRIVACIDAD, relativa, re.I):
            hay_politica = True
        try:
            texto = ruta.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        r.archivos_revisados += 1

        if ruta.name.startswith(".env") and ruta.name not in (".env.example", ".env.sample", ".env.template"):
            if not _en_gitignore(raiz, ruta.name):
                r.hallazgos.append(Hallazgo(
                    "seguridad", "alta",
                    "Hay un archivo de variables de entorno que no está en .gitignore: sus claves pueden terminar publicadas.",
                    relativa,
                ))

        if re.search(HASH_CONTRASENAS, texto):
            hay_hash = True
        if re.search(ELIMINAR_CUENTA, texto, re.I):
            hay_eliminar = True
        if re.search(EXPORTAR_DATOS, texto, re.I):
            hay_exportar = True
        if re.search(POLITICA_PRIVACIDAD, texto, re.I) and ruta.suffix.lower() in (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".js", ".ts", ".php"):
            hay_politica = True
        if re.search(FORMULARIO_DATOS, texto, re.I) and not re.search(CASILLA_CONSENTIMIENTO, texto, re.I):
            formularios_sin_casilla.append(relativa)

        for numero, linea in enumerate(texto.splitlines(), start=1):
            if len(linea) > 2000:
                continue
            ubicacion = f"{relativa}:{numero}"
            if not es_traduccion and not _COMENTARIO.match(linea):
                for tipo, patron in _PERSONALES.items():
                    if patron.search(linea):
                        _agregar(r.datos_personales, tipo, ubicacion)
                for tipo, patron in _SENSIBLES.items():
                    if _como_dato(patron, linea):
                        _agregar(r.datos_sensibles, tipo, ubicacion)
                if _MENORES.search(linea):
                    r.hay_menores = True
                if (hay_campo_contrasena is None and ruta.suffix.lower() in EXTENSIONES_CODIGO
                        and _CAMPO_CONTRASENA.search(linea)):
                    hay_campo_contrasena = ubicacion
            for servicio, patron in _SERVICIOS.items():
                if patron.search(linea):
                    _agregar(r.servicios_externos, servicio, ubicacion)
            for tipo, patron in _SECRETOS.items():
                m = patron.search(linea)
                if m and "EXAMPLE" not in m.group(0).upper() and not ruta.name.endswith((".example", ".sample")):
                    r.hallazgos.append(Hallazgo(
                        "seguridad", "alta",
                        f"Parece haber {tipo} escrita en el código. Muévela a una variable de entorno y cámbiala.",
                        relativa, numero,
                    ))
            if _LOGS.search(linea) and pii_regex.search(linea):
                r.hallazgos.append(Hallazgo(
                    "seguridad", "media",
                    "Se escriben datos personales en los registros (logs). Evítalo o enmascáralos.",
                    relativa, numero,
                ))
            m = _HTTP.search(linea)
            if m and not _HOSTS_DE_PRUEBA.search(m.group(0)) and "xmlns" not in linea.lower():
                r.hallazgos.append(Hallazgo(
                    "seguridad", "media",
                    f"Conexión sin cifrar ({m.group(0)}). Usa HTTPS.",
                    relativa, numero,
                ))

    if hay_campo_contrasena and not hay_hash:
        archivo, _, linea = hay_campo_contrasena.rpartition(":")
        r.hallazgos.append(Hallazgo(
            "seguridad", "media",
            "Hay contraseñas en el sistema pero no encontré un hash seguro (bcrypt, argon2, scrypt). "
            "Puede que se guarden en texto plano.",
            archivo, int(linea),
        ))
    for archivo in formularios_sin_casilla[:5]:
        r.hallazgos.append(Hallazgo(
            "consentimiento", "media",
            "Un formulario pide datos personales sin una casilla de aceptación de la política de privacidad.",
            archivo,
        ))
    if r.trata_datos and not hay_politica:
        r.hallazgos.append(Hallazgo(
            "informacion", "alta",
            "El código trata datos personales pero no encontré en él una página o enlace a la política de privacidad.",
        ))
    if r.trata_datos and not hay_eliminar:
        r.hallazgos.append(Hallazgo(
            "derechos", "media",
            "No encontré una función para eliminar la cuenta o los datos de una persona.",
        ))
    if r.trata_datos and not hay_exportar:
        r.hallazgos.append(Hallazgo(
            "portabilidad", "info",
            "No encontré una función para exportar los datos de una persona.",
        ))
    for tipo, lugares in r.datos_sensibles.items():
        r.hallazgos.append(Hallazgo(
            "datos_sensibles", "media",
            f"El código parece tratar datos sensibles de {tipo}. Revisa que tengas consentimiento explícito.",
            *lugares[0].rsplit(":", 1)[:1], int(lugares[0].rsplit(":", 1)[1]),
        ))
    for servicio, lugares in r.servicios_externos.items():
        r.hallazgos.append(Hallazgo(
            "transferencia_internacional", "info",
            f"Usa {servicio}, que puede guardar datos fuera de Ecuador. Infórmalo y revisa sus garantías.",
            *lugares[0].rsplit(":", 1)[:1], int(lugares[0].rsplit(":", 1)[1]),
        ))
    return r
