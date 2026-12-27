"""Genera un borrador de política de privacidad a partir de lo que encontró el agente.

Cubre los puntos que pide el Art. 12 de la LOPDP. Los datos que el agente no puede saber (nombre
legal, RUC, correo de contacto, plazos) quedan entre corchetes para que la empresa los complete.
"""

from datetime import date

from .escaner_codigo import ResultadoCodigo


def _lista(items: list[str]) -> str:
    return "\n".join(f"- {i}" for i in items)


def generar(nombre: str, respuestas: dict[str, str] | None = None, codigo: ResultadoCodigo | None = None) -> str:
    respuestas = respuestas or {}
    si = lambda clave: respuestas.get(clave) in ("si", "no_se")  # noqa: E731

    datos = sorted(codigo.datos_personales) if codigo and codigo.datos_personales else []
    if not datos:
        datos = ["[nombre completo]", "[correo electrónico]", "[teléfono]"]
    sensibles = sorted(codigo.datos_sensibles) if codigo and codigo.datos_sensibles else []
    servicios = sorted(codigo.servicios_externos) if codigo and codigo.servicios_externos else []

    s = []
    s.append(f"# Política de privacidad de {nombre}")
    s.append("")
    s.append(f"Última actualización: {date.today().isoformat()}")
    s.append("")
    s.append("> Borrador generado por Agente LOPDP. Complete lo que está entre corchetes y revíselo antes "
             "de publicarlo. No es asesoría legal.")
    s.append("")
    s.append("## 1. Quién es el responsable")
    s.append(f"{nombre}, [razón social], RUC [número], con domicilio en [dirección], es responsable del "
             "tratamiento de sus datos personales. Contacto para temas de privacidad: [correo de privacidad].")
    if si("sector_publico") or si("alto_riesgo"):
        s.append("")
        s.append("Nuestro delegado de protección de datos es [nombre], y puede escribirle a [correo del delegado].")
    s.append("")
    s.append("## 2. Qué datos recogemos")
    s.append(_lista(datos))
    if sensibles or si("trata_sensibles"):
        s.append("")
        s.append("También tratamos datos sensibles: " + (", ".join(sensibles) if sensibles else "[cuáles]")
                 + ". Solo lo hacemos con su consentimiento explícito o en los casos que permite el Art. 26 de la LOPDP.")
    if si("trata_menores"):
        s.append("")
        s.append("Si tratamos datos de niñas, niños o adolescentes, pedimos la autorización de su representante legal.")
    s.append("")
    s.append("## 3. Finalidad: para qué los usamos y con qué base legal")
    s.append(_lista([
        "[Fin 1, por ejemplo: procesar sus pedidos]: ejecución del contrato.",
        "[Fin 2, por ejemplo: facturación]: obligación legal.",
        "[Fin 3, por ejemplo: enviarle promociones]: su consentimiento, que puede retirar cuando quiera.",
    ]))
    if si("usa_automatizadas"):
        s.append("")
        s.append("Usamos decisiones automatizadas para [cuál]. Puede pedir que una persona revise la decisión, "
                 "conocer los criterios e impugnarla.")
    s.append("")
    s.append("## 4. Cuánto tiempo los guardamos")
    s.append("Conservamos sus datos [plazo] o mientras exista una obligación legal que lo exija. Después los "
             "eliminamos o los anonimizamos.")
    s.append("")
    s.append("## 5. Con quién los compartimos")
    destinatarios = ["[proveedores que tratan datos por nosotros, por ejemplo hosting o contabilidad], con contrato de encargo"]
    destinatarios.append("autoridades, cuando la ley lo exige")
    s.append(_lista(destinatarios))
    if servicios or si("datos_fuera"):
        s.append("")
        s.append("## 6. Transferencias internacionales")
        lista = ", ".join(servicios) if servicios else "[servicios]"
        s.append(f"Algunos datos se guardan o procesan fuera de Ecuador mediante {lista}. Lo hacemos con "
                 "proveedores que ofrecen garantías adecuadas de protección, según los Arts. 55 a 60 de la LOPDP.")
    s.append("")
    s.append("## Sus derechos")
    s.append("Usted puede pedir acceso, rectificación, actualización, eliminación, oposición, suspensión del "
             "tratamiento y portabilidad de sus datos, y retirar su consentimiento cuando quiera. Para ejercer "
             "sus derechos, envíe un correo a [correo de privacidad]; respondemos de forma gratuita en máximo 15 días.")
    s.append("")
    s.append("Consecuencias de no entregar sus datos: si no nos entrega los datos necesarios, no podremos [prestar el servicio].")
    s.append("")
    s.append("## Reclamos")
    s.append("Si cree que no respetamos sus derechos, puede presentar un reclamo ante la Superintendencia de "
             "Protección de Datos Personales.")
    s.append("")
    s.append("## Seguridad")
    s.append("Protegemos sus datos con medidas como cifrado, control de accesos y respaldos. Si ocurre una "
             "vulneración que ponga en riesgo sus derechos, le avisaremos sin demora.")
    return "\n".join(s) + "\n"
