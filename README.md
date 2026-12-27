# Agente LOPDP

Revisa si tu negocio cumple la **Ley Orgánica de Protección de Datos Personales (LOPDP)** del
Ecuador y te da una lista de pasos para cumplirla.

Responde al problema
["Agente LOPDP"](https://soluciones.redplanettribe.org/problemas/12-agente-lopdp) publicado en
[soluciones.redplanettribe.org](https://soluciones.redplanettribe.org): pequeñas empresas que no
tienen dinero para abogados y necesitan saber si cumplen la ley.

## Qué hace

1. **Te hace preguntas** sobre cómo manejas los datos (sí / no / no sé). Solo pregunta lo que te
   aplica: si no tratas datos de menores, no te pregunta por ellos.
2. **Revisa tu código** (opcional): encuentra qué datos personales y sensibles manejas, contraseñas
   sin cifrar, claves escritas en el código, conexiones sin HTTPS, datos personales en los logs,
   formularios sin casilla de consentimiento, servicios que envían datos fuera del país, y si
   falta la política de privacidad o la opción de borrar la cuenta.
3. **Revisa tus documentos legales** (opcional): comprueba que tu política de privacidad tenga lo
   que pide el Art. 12 y que tus contratos con proveedores tengan las cláusulas de encargo.
4. **Te entrega un informe** con el estado de 18 obligaciones de la ley, cada una con su artículo,
   y los pasos para cumplir, ordenados por urgencia.
5. **Te escribe el borrador de tu política de privacidad** con lo que encontró en tu código: qué
   datos recoges, qué servicios los llevan fuera del país y los derechos que pide el Art. 12. Solo
   completas lo que está entre corchetes.
6. **Vigila tu proyecto en cada cambio**: como GitHub Action, revisa cada push o pull request y
   deja el informe en el resumen del chequeo.

Todo corre en tu computadora. Tu código y tus documentos no se envían a ningún servidor.

Mira un informe de ejemplo en [`ejemplos/informe-ejemplo.md`](ejemplos/informe-ejemplo.md).

## Instalación

Necesitas Python 3.10 o más nuevo. No usa librerías externas.

```sh
git clone https://github.com/juanmasvc-source/agente-lopdp
cd agente-lopdp
pip install .
```

Para leer documentos PDF, instala también `pdftotext` (paquete `poppler-utils` en Linux,
`poppler` en macOS con Homebrew). Los `.docx`, `.md`, `.txt` y `.html` se leen sin nada extra.

## Uso

Solo el cuestionario:

```sh
agente-lopdp
```

Cuestionario, código y documentos, con el informe guardado en un archivo:

```sh
agente-lopdp --codigo ./mi-proyecto --docs ./documentos-legales --nombre "Mi Tienda" --salida informe.md
```

Sin preguntas en la terminal, con las respuestas en un archivo (útil para automatizar o para un
asistente de IA, ver [`AGENTE.md`](AGENTE.md)):

```sh
agente-lopdp --plantilla-respuestas > respuestas.json   # edita las respuestas: si, no o no_se
agente-lopdp --codigo . --respuestas respuestas.json --formato json
```

| Opción | Qué hace |
|---|---|
| `--codigo CARPETA` | Revisa el código fuente de esa carpeta. |
| `--docs RUTA...` | Revisa documentos o carpetas con la política de privacidad y contratos. |
| `--respuestas ARCHIVO` | Usa respuestas de un JSON en vez de preguntar. |
| `--sin-preguntas` | Evalúa solo con el código y los documentos. |
| `--plantilla-respuestas` | Imprime un JSON con todas las preguntas para llenar. |
| `--incluir-pruebas` | Revisa también las carpetas de pruebas, que se saltan por defecto. |
| `--formato markdown\|json` | Formato del informe (Markdown por defecto). |
| `--salida ARCHIVO` | Guarda el informe en un archivo. |
| `--nombre TEXTO` | Nombre del negocio en el informe. |
| `--generar-politica ARCHIVO` | Escribe un borrador de política de privacidad. |

Borrador de política de privacidad, listo para completar:

```sh
agente-lopdp --codigo ./mi-proyecto --nombre "Mi Tienda" --generar-politica politica-privacidad.md
```

### En cada pull request (GitHub Actions)

Crea `.github/workflows/lopdp.yml` en tu proyecto:

```yaml
name: lopdp
on: [push, pull_request]
jobs:
  lopdp:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: juanmasvc-source/agente-lopdp@main
        with:
          docs: docs/legal              # opcional
          fallar-si-no-cumple: "false"  # "true" para bloquear cambios que no cumplen
```

El informe aparece en el resumen de cada ejecución.

El programa termina con código `1` si alguna obligación sale como "No cumple", así que puedes
usarlo en una revisión automática (por ejemplo, en GitHub Actions).

## Cómo decide el estado de cada obligación

- **❌ No cumple**: respondiste "no", o el código tiene un problema grave (por ejemplo, una
  contraseña escrita en el código).
- **⚠️ Revisar**: respondiste "no sé", o el análisis encontró algo por mejorar.
- **✅ Cumple**: respondiste "sí" y el análisis no encontró problemas.
- **➖ No aplica**: según tus respuestas, esa obligación no es para tu caso.
- **❔ Sin información**: faltan respuestas.

Lo que encuentra el código pesa más que las respuestas: si dices que no tratas datos de salud
pero el código tiene un campo `diagnostico`, te pide revisarlo.

## Límites

- **No es asesoría legal.** Es una guía práctica para empezar. Para decisiones importantes, consulta
  a un abogado o a la Superintendencia de Protección de Datos Personales.
- El análisis del código usa patrones de texto: puede marcar cosas que no son problema y no ver
  otras. Revisa cada hallazgo.
- La revisión de documentos busca palabras clave; no entiende si lo que dice la política es cierto.
- Se basa en el texto de la LOPDP (Registro Oficial Suplemento 459, 26 de mayo de 2021). No cubre
  todavía todo el Reglamento ni las resoluciones de la Superintendencia.

## Desarrollo

```sh
pip install -e ".[test]"
pytest
```

Las obligaciones están en `src/agente_lopdp/obligaciones.py` y las preguntas en
`src/agente_lopdp/cuestionario.py`. Si sabes de la ley y ves un error, abre un issue o un PR.

## Licencia

[MIT](LICENSE).
