<p align="center">
  <img src="https://raw.githubusercontent.com/juanmasvc-source/agente-lopdp/main/assets/logo.svg" alt="Logo de Agente LOPDP" width="160" />
</p>

<h1 align="center">Agente LOPDP</h1>

<p align="center"><b>Revisa si tu negocio cumple la Ley de Protección de Datos Personales del Ecuador y te dice qué hacer, sin pagar un abogado.</b></p>

<p align="center">
  <a href="#cómo-usarlo">Cómo usarlo</a> ·
  <a href="ejemplos/informe-ejemplo.md">Informe de ejemplo</a> ·
  <a href="LICENSE">Licencia MIT</a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/juanmasvc-source/agente-lopdp/main/assets/capturas/terminal.png" alt="El agente hace preguntas de sí o no en la terminal y guarda el informe" width="820" />
</p>

## Para qué sirve

- **Te pregunta** cómo manejas los datos (sí, no, no sé), solo lo que te aplica.
- **Revisa tu código**: datos sensibles, contraseñas sin cifrar, claves en el código, formularios sin consentimiento y servicios que envían datos fuera del país.
- **Te entrega un informe** con 18 obligaciones de la ley, cada una con su artículo y los pasos para cumplir, ordenados por urgencia.
- **Escribe el borrador de tu política de privacidad** con lo que encontró.
- **Funciona como GitHub Action**: revisa cada cambio de tu proyecto.

Todo corre en tu computadora: tu código y tus documentos no se envían a ningún servidor.

## Cómo se ve

<table>
  <tr>
    <td width="50%"><img src="https://raw.githubusercontent.com/juanmasvc-source/agente-lopdp/main/assets/capturas/informe.png" alt="Tabla con el estado de cada obligación de la LOPDP" /></td>
    <td width="50%"><img src="https://raw.githubusercontent.com/juanmasvc-source/agente-lopdp/main/assets/capturas/pasos.png" alt="Pasos concretos para cumplir, con lo que encontró en el código" /></td>
  </tr>
  <tr>
    <td align="center">El estado de cada obligación, con su artículo</td>
    <td align="center">Qué hacer primero y qué encontró en tu código</td>
  </tr>
</table>

<sub>Capturas con un proyecto de prueba y respuestas de ejemplo, sin datos reales.</sub>

## Cómo usarlo

Necesitas Python 3.10 o más nuevo. No usa librerías externas.

```sh
git clone https://github.com/juanmasvc-source/agente-lopdp
cd agente-lopdp
pip install .
agente-lopdp --codigo ./mi-proyecto --nombre "Mi Tienda" --salida informe.md
```

<details>
<summary><b>Todas las opciones</b></summary>

Solo el cuestionario: `agente-lopdp`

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

</details>

<details>
<summary><b>Cómo decide el estado de cada obligación</b></summary>

- **❌ No cumple**: respondiste "no", o el código tiene un problema grave (por ejemplo, una
  contraseña escrita en el código).
- **⚠️ Revisar**: respondiste "no sé", o el análisis encontró algo por mejorar.
- **✅ Cumple**: respondiste "sí" y el análisis no encontró problemas.
- **➖ No aplica**: según tus respuestas, esa obligación no es para tu caso.
- **❔ Sin información**: faltan respuestas.

Lo que encuentra el código pesa más que las respuestas: si dices que no tratas datos de salud
pero el código tiene un campo `diagnostico`, te pide revisarlo.

</details>

<details>
<summary><b>Límites</b></summary>


- **No es asesoría legal.** Es una guía práctica para empezar. Para decisiones importantes, consulta
  a un abogado o a la Superintendencia de Protección de Datos Personales.
- El análisis del código usa patrones de texto: puede marcar cosas que no son problema y no ver
  otras. Revisa cada hallazgo.
- La revisión de documentos busca palabras clave; no entiende si lo que dice la política es cierto.
- Se basa en el texto de la LOPDP (Registro Oficial Suplemento 459, 26 de mayo de 2021). No cubre
  todavía todo el Reglamento ni las resoluciones de la Superintendencia.

</details>

<details>
<summary><b>Desarrollo</b></summary>

```sh
pip install -e ".[test]"
pytest
```

Las obligaciones están en `src/agente_lopdp/obligaciones.py` y las preguntas en
`src/agente_lopdp/cuestionario.py`. Si sabes de la ley y ves un error, abre un issue o un PR.

Para leer documentos PDF, instala también `pdftotext` (paquete `poppler-utils` en Linux,
`poppler` en macOS con Homebrew). Los `.docx`, `.md`, `.txt` y `.html` se leen sin nada extra.

</details>

---

Responde al problema ["Agente LOPDP"](https://soluciones.redplanettribe.org/problemas/12-agente-lopdp) de [soluciones.redplanettribe.org](https://soluciones.redplanettribe.org). **No es asesoría legal**: es una guía práctica para empezar. Licencia [MIT](LICENSE).
