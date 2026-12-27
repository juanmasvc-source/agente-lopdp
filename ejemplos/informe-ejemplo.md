# Informe de cumplimiento LOPDP: Tienda de ejemplo

Fecha: 2026-12-27

> Este informe es una guía automática basada en la Ley Orgánica de Protección de Datos Personales del Ecuador. No es asesoría legal. Para decisiones importantes, consulta a un abogado o a la Superintendencia de Protección de Datos Personales.

## Resultado

**No estás en cumplimiento con la LOPDP.**

Cumplimiento estimado: **7%** de las obligaciones que te aplican.

| Obligación | Artículos | Estado |
|---|---|---|
| Base legal para tratar datos | Art. 7 | ⚠️ Revisar |
| Consentimiento válido | Art. 8 | ❌ No cumple |
| Informar a las personas (política de privacidad) | Art. 12 | ❌ No cumple |
| Atender los derechos de las personas | Arts. 13 a 16 y 19 | ❌ No cumple |
| Portabilidad de datos | Art. 17 | ❌ No cumple |
| Datos sensibles | Arts. 25 y 26 | ⚠️ Revisar |
| Datos de niñas, niños y adolescentes | Arts. 21 y 24 | ➖ No aplica |
| Decisiones automatizadas | Art. 20 | ➖ No aplica |
| Medidas de seguridad | Arts. 37 y 41 | ❌ No cumple |
| Análisis de riesgos | Art. 40 | ❌ No cumple |
| Evaluación de impacto | Art. 42 | ➖ No aplica |
| Plan para vulneraciones de seguridad | Arts. 43 y 46 | ❌ No cumple |
| Delegado de protección de datos | Art. 48 | ➖ No aplica |
| Contratos con proveedores (encargados) | Arts. 34 y 35 | ❌ No cumple |
| Transferencias internacionales | Arts. 55 a 60 | ⚠️ Revisar |
| Registro Nacional de Protección de Datos | Arts. 47 y 51 | ❌ No cumple |
| Privacidad desde el diseño y políticas internas | Arts. 39 y 67 | ✅ Cumple |
| Plazos de conservación | Art. 10 (principios) | ❌ No cumple |

## Pasos para estar en cumplimiento

Empieza por arriba: están ordenados por urgencia.

### 1. Consentimiento válido (Art. 8) — ❌ No cumple

El consentimiento debe ser libre, específico, informado e inequívoco, y la persona puede retirarlo en cualquier momento.

Por qué: Respondiste que no lo cumples.

Lo que encontró el agente:

- Un formulario pide datos personales sin una casilla de aceptación de la política de privacidad. (`templates/registro.html`)

Qué hacer:

1. Agrega en tus formularios una casilla sin marcar para aceptar la política de privacidad.
1. Pide un consentimiento separado para cada fin distinto (por ejemplo, marketing aparte).
1. Guarda cuándo y cómo dio cada persona su consentimiento.
1. Ofrece una forma simple de retirar el consentimiento (enlace o correo).

### 2. Informar a las personas (política de privacidad) (Art. 12) — ❌ No cumple

Antes de recoger datos debes informar para qué se usan, la base legal, el tiempo de conservación, con quién se comparten, los derechos y cómo reclamar.

Por qué: El análisis encontró problemas graves.

Lo que encontró el agente:

- El código trata datos personales pero no encontré en él una página o enlace a la política de privacidad.
- Al documento le falta: Identidad y contacto del responsable. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Fines del tratamiento. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Base legal. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Tipos de datos que se recogen. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Plazo de conservación. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Destinatarios o terceros. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Transferencias internacionales. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Derechos del titular. (`politica_privacidad_incompleta.md`)
- Al documento le falta: Cómo ejercer los derechos. (`politica_privacidad_incompleta.md`)
- … y 4 más.

Qué hacer:

1. Publica una política de privacidad en tu sitio y en tus formularios.
1. Incluye: quién eres y cómo contactarte, fines, base legal, plazo de conservación, destinatarios, transferencias internacionales, derechos y cómo ejercerlos, y el derecho a reclamar ante la Superintendencia de Protección de Datos Personales.
1. Si recibes datos de otra fuente, informa a la persona en máximo 30 días o en el primer contacto.

### 3. Atender los derechos de las personas (Arts. 13 a 16 y 19) — ❌ No cumple

Las personas pueden pedir acceso, rectificación, eliminación, oposición y suspensión. Las solicitudes de acceso, rectificación, eliminación y oposición se responden en máximo 15 días.

Por qué: Respondiste que no lo cumples.

Lo que encontró el agente:

- No encontré una función para eliminar la cuenta o los datos de una persona.

Qué hacer:

1. Crea un correo o formulario para recibir solicitudes de derechos.
1. Define quién responde y lleva un registro con la fecha de cada solicitud.
1. Responde en máximo 15 días y de forma gratuita.
1. Asegúrate de que tu sistema pueda corregir y borrar los datos de una persona.

### 4. Medidas de seguridad (Arts. 37 y 41) — ❌ No cumple

Debes aplicar medidas de seguridad adecuadas (cifrado, seudonimización, control de accesos) y comprobar periódicamente que funcionan.

Por qué: El análisis encontró problemas graves.

Lo que encontró el agente:

- Hay un archivo de variables de entorno que no está en .gitignore: sus claves pueden terminar publicadas. (`.env`)
- Parece haber una contraseña escrita en el código. Muévela a una variable de entorno y cámbiala. (`app.py:5`)
- Conexión sin cifrar (http://pagos.ejemplo-tienda.ec). Usa HTTPS. (`app.py:6`)
- Se escriben datos personales en los registros (logs). Evítalo o enmascáralos. (`app.py:15`)
- Hay contraseñas en el sistema pero no encontré un hash seguro (bcrypt, argon2, scrypt). Puede que se guarden en texto plano. (`app.py:9`)

Qué hacer:

1. Guarda las contraseñas con un hash seguro (bcrypt, argon2 o scrypt), nunca en texto plano.
1. Saca las claves y contraseñas del código y ponlas en variables de entorno.
1. Usa HTTPS en todas las conexiones.
1. Limita quién accede a los datos y haz respaldos.
1. Revisa la seguridad al menos una vez al año.

### 5. Plan para vulneraciones de seguridad (Arts. 43 y 46) — ❌ No cumple

Si hay una vulneración, debes avisar a la Autoridad en máximo 5 días y a las personas afectadas en máximo 3 días cuando hay riesgo para sus derechos. Un encargado avisa al responsable en máximo 2 días.

Por qué: Respondiste que no lo cumples.

Qué hacer:

1. Escribe un plan corto: quién detecta, quién decide y quién notifica.
1. Ten lista una plantilla de aviso a la Superintendencia y a las personas afectadas.
1. Lleva un registro de cada incidente.

### 6. Análisis de riesgos (Art. 40) — ❌ No cumple

Debes analizar los riesgos, amenazas y vulnerabilidades de tus tratamientos.

Por qué: Respondiste que no lo cumples.

Qué hacer:

1. Lista qué podría salir mal con cada base de datos (robo, pérdida, acceso indebido).
1. Anota qué medida reduce cada riesgo y revisa la lista cada año.

### 7. Contratos con proveedores (encargados) (Arts. 34 y 35) — ❌ No cumple

Si un proveedor trata datos por ti (hosting, CRM, nómina, contador), necesitas un contrato que lo limite a tus instrucciones, le prohíba otros usos y diga qué pasa con los datos al terminar.

Por qué: Respondiste que no lo cumples.

Qué hacer:

1. Haz una lista de tus proveedores que ven datos personales.
1. Firma con cada uno un contrato o anexo de protección de datos.
1. El contrato debe decir: solo tus instrucciones, confidencialidad, seguridad, y devolver o destruir los datos al terminar.

### 8. Registro Nacional de Protección de Datos (Arts. 47 y 51) — ❌ No cumple

Debes reportar y mantener al día en el Registro Nacional tus bases de datos: fines, tipos de datos, destinatarios y plazos de conservación.

Por qué: Respondiste que no lo cumples.

Qué hacer:

1. Haz un inventario de tus bases de datos (qué datos, para qué, por cuánto tiempo, con quién).
1. Regístralas en el Registro Nacional de la Superintendencia de Protección de Datos Personales.

### 9. Plazos de conservación (Art. 10 (principios)) — ❌ No cumple

Los datos se guardan solo el tiempo necesario para su fin y luego se eliminan o anonimizan.

Por qué: Respondiste que no lo cumples.

Qué hacer:

1. Define cuánto tiempo guardas cada tipo de dato.
1. Programa la eliminación o anonimización al vencer ese plazo.

### 10. Portabilidad de datos (Art. 17) — ❌ No cumple

La persona puede pedir sus datos en un formato estructurado, común y legible por máquina.

Por qué: Respondiste que no lo cumples.

Lo que encontró el agente:

- No encontré una función para exportar los datos de una persona.

Qué hacer:

1. Agrega una forma de exportar los datos de una persona en CSV o JSON.

### 11. Base legal para tratar datos (Art. 7) — ⚠️ Revisar

Cada uso de datos personales necesita una base legítima: consentimiento, obligación legal, contrato, interés legítimo u otra de las que lista la ley.

Por qué: Respondiste que no sabes.

Qué hacer:

1. Haz una lista de cada uso que das a los datos (ventas, facturación, marketing, nómina).
1. Anota junto a cada uso su base legal (consentimiento, contrato, obligación legal, interés legítimo).
1. Deja de usar los datos en los usos que no tengan base legal.

### 12. Datos sensibles (Arts. 25 y 26) — ⚠️ Revisar

Los datos de salud, etnia, religión, orientación sexual, biométricos y otros sensibles solo se tratan en los casos que permite el Art. 26, como el consentimiento explícito.

Por qué: El análisis encontró puntos por mejorar.

Lo que encontró el agente:

- El código parece tratar datos sensibles de salud. Revisa que tengas consentimiento explícito. (`app.py:9`)

Qué hacer:

1. Identifica qué datos sensibles recoges y si de verdad los necesitas.
1. Pide consentimiento explícito y por escrito para tratarlos, o documenta la excepción del Art. 26 que aplica.
1. Protégelos con más seguridad: cifrado y acceso solo para quien lo necesita.

### 13. Transferencias internacionales (Arts. 55 a 60) — ⚠️ Revisar

Enviar datos fuera de Ecuador (por ejemplo, a una nube en otro país) solo se permite a países con nivel adecuado, con garantías adecuadas, con autorización o en las excepciones de la ley.

Por qué: Respondiste que no sabes.

Lo que encontró el agente:

- Usa Google Analytics, que puede guardar datos fuera de Ecuador. Infórmalo y revisa sus garantías. (`templates/registro.html:2`)

Qué hacer:

1. Identifica qué servicios guardan datos fuera de Ecuador.
1. Revisa que el proveedor ofrezca garantías adecuadas (cláusulas contractuales de protección de datos).
1. Informa estas transferencias en tu política de privacidad.

## Datos que encontró el agente en tu código

Archivos revisados: 3.

Datos personales: correo electrónico, cédula / identificación, teléfono.

Datos sensibles: salud.

Servicios externos: Google Analytics.

## Documentos revisados

- **politica_privacidad_incompleta.md** (Política de privacidad): cubre 0 de 13 puntos.

## Tus respuestas

- ¿Tu negocio recoge o guarda datos personales (nombres, cédulas, correos, teléfonos, direcciones) de clientes, empleados o usuarios? **Sí**
- ¿Sabes en qué base legal se apoya cada uso que das a los datos (consentimiento, contrato, obligación legal o interés legítimo)? **No sé**
- Cuando pides consentimiento, ¿es una casilla que la persona marca por sí misma, separada para cada fin, y puede retirarlo cuando quiera? **No**
- ¿Informas antes de recoger los datos para qué los usas, cuánto tiempo los guardas, con quién los compartes y cómo ejercer sus derechos (por ejemplo, con una política de privacidad)? **Sí**
- ¿Tienes un correo o formulario para que las personas pidan ver, corregir o borrar sus datos, y respondes en máximo 15 días? **No**
- ¿Puedes entregar los datos de una persona en un archivo como CSV o JSON si te lo pide? **No**
- ¿Tratas datos sensibles (salud, etnia, religión, orientación sexual, datos biométricos como huellas o rostro, discapacidad)? **No**
- ¿Tratas datos de niñas, niños o adolescentes (menores de 18 años)? **No**
- ¿Tomas decisiones sobre personas con un sistema automático (puntajes de crédito, perfiles, filtros de candidatos)? **No**
- ¿Proteges los datos con medidas como contraseñas cifradas, control de quién accede y respaldos, y las revisas al menos una vez al año? **No sé**
- ¿Has hecho una lista de los riesgos de tus datos (robo, pérdida, acceso indebido) y de qué haces para reducirlos? **No**
- ¿Haces monitoreo sistemático a gran escala (por ejemplo, cámaras en zonas públicas), perfiles automáticos con efectos legales o tratas datos sensibles de muchas personas? **No**
- ¿Tu organización es una entidad del sector público? **No**
- ¿Tienes un plan para avisar a la Superintendencia en máximo 5 días y a las personas afectadas en máximo 3 días si hay una filtración de datos? **No**
- ¿Usas proveedores que ven o guardan datos por ti (hosting, CRM, nómina, contador, agencia de marketing)? **Sí**
- ¿Tienes con cada uno un contrato que diga que solo usan los datos según tus instrucciones y que los devuelven o destruyen al terminar? **No**
- ¿Guardas o envías datos fuera de Ecuador (por ejemplo, Google, AWS, Microsoft, Mailchimp o servidores en otro país)? **Sí**
- ¿Revisaste que esos proveedores den garantías de protección de datos y lo informas en tu política de privacidad? **No sé**
- ¿Registraste tus bases de datos en el Registro Nacional de Protección de Datos Personales? **No**
- ¿Recoges solo los datos que de verdad necesitas y tienes una política interna de protección de datos para tu equipo? **Sí**
- ¿Tienes definido cuánto tiempo guardas cada dato y lo eliminas al terminar ese plazo? **No**
