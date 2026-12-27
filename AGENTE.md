# Usar el Agente LOPDP con un asistente de IA

Si usas un asistente de programación con IA (Claude Code, Gemini CLI, Cursor u otro), puedes
pedirle que haga la revisión completa por ti. Copia este texto en el asistente, abierto en la
carpeta de tu proyecto:

```text
Quiero revisar si mi proyecto cumple la Ley Orgánica de Protección de Datos Personales del Ecuador.
1. Instala la herramienta: pip install git+https://github.com/juanmasvc-source/agente-lopdp
2. Ejecuta: agente-lopdp --plantilla-respuestas > respuestas.json
3. Hazme, una por una, las preguntas de respuestas.json (usa el texto de cada pregunta que
   aparece en el informe o en src/agente_lopdp/cuestionario.py) y guarda mis respuestas
   como "si", "no" o "no_se".
4. Ejecuta: agente-lopdp --codigo . --docs <carpeta de mis documentos legales> --respuestas respuestas.json --salida informe-lopdp.md
5. Léeme el resultado en pocas líneas y ayúdame con el primer paso de la lista
   "Pasos para estar en cumplimiento".
No envíes mis datos ni mi código a ningún servicio externo.
```

El análisis de la herramienta corre en tu computadora: no envía tu código ni tus documentos a
ningún servidor. Ten en cuenta que el asistente de IA que uses sí puede enviar a su proveedor lo
que lee de tu proyecto.
