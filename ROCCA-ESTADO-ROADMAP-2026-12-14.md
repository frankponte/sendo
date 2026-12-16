# Rocca y elsendo · Estado y roadmap de la semana

Fecha: lunes 14 dic 2026. Verificado contra producción, repos y tickets de hoy. Lo que no pude verificar está marcado como **no verificado**.

---

## 1. Respuesta corta

| Pregunta | Respuesta |
|---|---|
| ¿Cuándo puede Rocca cobrar con la web y la plataforma? | **Mejor caso: 22–23 dic** si Rocca entrega copy y fotos el miércoles 16. **Realista: primera semana de enero 2027** (feriados 25 dic y 1 ene). |
| ¿Hace falta una pasarela para empezar? | **No.** La visita se puede cobrar por pago móvil o transferencia con referencia, y el equipo confirma. El código ya lo contempla. Una pasarela automatiza, no habilita. |
| ¿Qué bloquea de verdad? | Contenido de Rocca (copy, fotos, decisiones) y terminar el flujo de cobro de la visita. La tecnología de la web ya está casi lista. |
| ¿Meta (WhatsApp e Instagram) es necesario para el primer cobro? | **No.** La verificación de Meta la fija Meta y puede tardar semanas. Va en paralelo, no en el camino crítico. |
| ¿Se pueden convertir comentarios de Instagram en leads? | **Sí.** Con el webhook de `comments` y una respuesta privada. Ver sección 5. |

---

## 2. Estado de Rocca (verificado hoy)

| Área | Estado real | Problema o falta |
|---|---|---|
| Home `roccaingenieria.com` | En línea (200). | **El texto de demostración está visible al público:** "Portafolio de demostración: imágenes y categorías ilustrativas" y "Imagen conceptual" (presente en el bundle de producción). Hay que quitarlo antes de cualquier campaña. |
| Fotos | Hero: foto genérica de arquitectura, 537×394 px. Proyectos: 232–277×101 px. | No son obras de Rocca. Son demasiado pequeñas para escritorio. Falta licencia de uso. |
| Logo | `rocca-logo.png` y `rocca-logo-light.png`. | Confirmar que es el logo oficial y pedir versión vectorial (SVG). |
| Copy | Borrador en `fe-rocca-main/src/content/rocca.ts`. | Pendiente de aprobación de Rocca (ticket #31). |
| Formulario | Producción envía a `https://portal.roccaingenieria.com/rocca/lead`. El endpoint responde (valida origen e idempotencia). | **No probé un lead real de extremo a extremo** para no crear registros en el CRM de producción. Falta confirmar que llega al CRM y al correo `ventas@`. |
| Código del formulario y del inbox | Rama `feat/inbox-agent-flow` del repo `fe-rocca-inbox-agent`. | **No está en `main`.** Producción corre código que no está versionado en la rama principal. Ticket #76 y #53. |
| `main` de `fe-rocca` | `CONFIG.leadEndpoint` vacío en el repo. | Desfase con producción: el repo no describe lo que está desplegado. |
| Instagram (`/instagram`) | En línea (200). | Origen `instagram` ya marcado. Falta prueba en teléfono real (#58). |
| WhatsApp | `CONFIG.whatsappNumber` vacío. | Depende de número nuevo y de Meta (ticket #58). |
| Cobro de visita (US$30 por defecto) | Modelo en Odoo: estados, monto, token de pago, reporte de pago y confirmación que crea evento de calendario. | **Aproximadamente 40 % hecho.** Faltan: botones en la vista del lead, página pública `/rocca/pago/<token>`, formulario para reportar el pago, y pruebas. Nada pone el lead en "Por pagar" automáticamente. |
| Odoo de producción | Según `direccion.md` y el handoff, corre en la cuenta AWS de sendo (`961341521204`) mientras la de Rocca no esté lista. (Verificar en el devbox/infra; no lo confirmé directamente.) | Contradice la decisión de "datos de clientes en la cuenta de Rocca" (ver sección 6). |
| Respaldos | Ticket #30 abierto. | **Sin prueba de restauración.** Ya hay leads reales. Riesgo alto. |
| Datos de prueba en CI | Copia neutralizada de producción en `ci.roccaingenieria.com` (ticket #65). | Política de purga pendiente. `noindex` pendiente. |
| Acuerdo de datos y alcance | Ticket #22 abierto. | Sin firma. Bloquea el uso con clientes reales. |
| Texto de privacidad | Ticket #69. | Pendiente de Rocca. Lo exige también la app de Meta. |
| Video del hero | Ticket #56. | Derechos y subtítulos sin confirmar. |
| Pago de la visita, moneda, proveedor, horarios | Sin decidir. | Decisión de Rocca (ticket #35 y pendientes del handoff). |

Documentación desactualizada:
- El handoff del 12 dic dice que el formulario "no envía nada". El bundle de producción sí tiene endpoint. Hay que actualizar el handoff.
- `docs/tenants/rocca.md` y `docs/proposals/rocca.md` dicen que el Odoo de Rocca va en cuenta AWS propia. `docs/rocca/proximos-pasos.md` dice que todo corre en la cuenta de sendo hasta que esté lista. Hay que decidir y alinear.
- `docs/research/pagos-venezuela.md` está sin llenar.

---

## 3. Estado de elsendo.dev (tu empresa)

| Pieza | Estado |
|---|---|
| `elsendo.dev`, `portal.elsendo.dev`, `app.elsendo.dev`, `p.elsendo.dev` | En línea (200). |
| `api.elsendo.dev/status` | 401 (esperado: requiere token). |
| `odoo.elsendo.dev` | No resuelve. Se renombró a `portal.elsendo.dev` (ticket #54, esperado). |
| `rocca.elsendo.dev` | Sigue mostrando **tu portafolio personal**. Confunde a Rocca. Decidir (ticket #23). |
| Landing: captación | **Sin formulario ni contacto.** Los CTA solo apuntan a secciones de la misma página. Hay que conectar el CTA a un formulario que cree leads en Odoo (STATUS, pendiente). |
| `fe-elsendo` (rama `feat/design-playground`) | `npm run check` **falla** en formato (6 archivos en `design/` y `ThemeSelect.tsx`). Es la rama de trabajo, no necesariamente la que está en producción. Verificar la rama desplegada antes de tocar. |
| Odoo de sendo (CRM) | Pipeline de sendo pendiente (ticket #4, P0). |
| Odoo de sendo: 2FA | Pendiente. Es público. |
| Odoo de sendo: respaldos | **Pendiente (ticket #11).** STATUS dice: "Odoo ya tiene datos reales y no hay respaldo automático." Es el riesgo más urgente de tu lado. |
| Gateway de IA (`sendo-ai-gateway`) | Desplegado en Lambda, agente Paula para Rocca. |
| Extensión web-search (ticket #22, P0) | Abierta. |
| Higiene de repos | Muchas worktrees y ramas (`fe-rocca-*`, `fe-elsendo-muse`, `fe-elsendo-content`), WIP sin commitear (`backend.hcl`, `.terraform.lock.hcl`), un stash y `apps/design-lab/` sin trackear. Tickets #53 y #67. |
| Presupuesto y kill switch | $10/mes con alertas; kill switch a $50/mes (documentado). |

---

## 4. Roadmap de esta semana (14–20 dic)

Supuesto: Rocca entrega contenido el miércoles 16. Si no llega, se mueve todo un día por cada día de retraso, salvo lo que no depende de él.

### Lunes 14 (hoy)
- [ ] **Tú:** aprobar quitar la sección de portafolio de demostración de la home (de producción). Yo la quito en el repo y propongo el despliegue.
- [ ] **Tú:** enviar a Rocca la solicitud de contenido (lista en la sección 7) y la solicitud de Meta (`docs/rocca/meta-solicitud-rocca.md`). La verificación de Meta es lo más lento; conviene empezarla ya.
- [ ] **Tú + hermano:** decidir el cobro de la visita: monto (US$30 por defecto), si se cobra antes de la visita, y método (pago móvil / transferencia).

### Martes 15 – Miércoles 16
- [ ] **Yo:** propuesta de copy de la home (sección 8) para que Rocca apruebe.
- [ ] **Yo (con tu OK):** prueba del formulario en producción con un lead marcado "PRUEBA"; confirmar que llega al CRM y a `ventas@`; borrarlo después.
- [ ] **Yo:** llevar `rocca_inbox` (formulario, inbox, visita) de la rama `feat/inbox-agent-flow` a `main`, para que el código de producción quede versionado.
- [ ] **Rocca:** entrega de copy, fotos y logo.

### Jueves 17 – Viernes 18
- [ ] **Yo:** terminar el flujo de cobro de la visita: botón "Enviar link de pago", página pública con datos de pago manual, formulario para reportar método y referencia, botón "Confirmar pago" y pruebas. Estimado: 2–3 días de trabajo.
- [ ] **Yo:** aplicar el contenido real a la home (fotos optimizadas en WebP, alt text, textos aprobados) y desplegar en CI primero.
- [ ] **Tú:** revisión en teléfono real de `/instagram` y del formulario (ticket #58).
- [ ] **Tú:** respaldo de producción de Odoo con prueba de restauración (ticket #30). **Antes de cobrar nada.**

### Sábado 19 – Domingo 20
- Descanso. Nada en producción.

### Semana del 21 de dic (corta por feriados)
- [ ] Publicar en producción tras tu OK.
- [ ] Primer caso de prueba real de punta a punta: lead → chatter → cobro manual de visita → confirmación → evento de calendario (criterio de "funciona" del `direccion.md`).
- [ ] Acuerdo de datos (#22) y texto de privacidad (#69) con Rocca.

### Pendientes de tu lado (elsendo), sin orden de urgencia salvo el primero
1. **Respaldos de Odoo de sendo (#11).** Hay datos reales.
2. 2FA en el Odoo público de sendo.
3. Decidir `rocca.elsendo.dev` (#23).
4. Arreglar el formato de `feat/design-playground` antes de mezclar.
5. Formulario de contacto en la landing de elsendo.dev, al CRM de sendo (después de #4).

---

## 5. Meta: opinión y orden recomendado

**Comentarios de Instagram → leads (sí, y es lo que más valor tiene para Rocca).**
- Webhook `comments` de la cuenta profesional de Rocca.
- Con una palabra clave (por ejemplo "COTIZAR"), se crea el lead en Odoo con origen `instagram` y se envía una **respuesta privada**.
- Límites de Meta: **una sola** respuesta privada por comentario, dentro de **7 días**. Solo se puede seguir escribiendo si la persona responde, y dentro de 24 h de su respuesta. Un comentario sin palabra clave no genera mensaje ni lead. [S1]
- Permisos: `instagram_manage_comments` y permiso de mensajes. Uso propio de Rocca, sin App Review (según `meta-roadmap.md`).
- No conviene responder a todos los comentarios: spam y riesgo de bloqueo. Solo con palabra clave.

**WhatsApp.** Útil, pero exige número nuevo, verificación del negocio y plantillas aprobadas para escribir fuera de la ventana de 24 h. Más lento y más caro de operar.

**Orden propuesto:**
1. Formulario y cobro manual de visita (esta semana y la siguiente). No dependen de Meta.
2. Trámite de Meta de Rocca (empezar ya; en paralelo).
3. Comentarios de Instagram → leads (no requiere número nuevo; empieza después de la verificación).
4. WhatsApp (cuando haya volumen y plantillas).

---

## 6. Riesgos

| Riesgo | Impacto | Acción |
|---|---|---|
| Copy y fotos de Rocca no llegan | Alto | Quitar el portafolio de demostración y usar solo servicios y proceso. |
| Odoo de producción sin respaldo probado | Alto | Ticket #30 antes de cobrar. |
| Datos de Rocca en la cuenta de sendo | Medio | Decidir y documentar. Ajustar el acuerdo de datos. |
| Copia de producción en CI accesible | Medio | `noindex` y purga (#65). |
| Código de producción fuera de `main` | Medio | Llevar `rocca_inbox` a `main` (esta semana). |
| Plazos de Meta fuera de nuestro control | Medio | No prometer fechas de WhatsApp/Instagram a Rocca. |
| Límites de cobro de la pasarela con cuenta sin verificar | Bajo (si no se usa pasarela) | Ver sección 7. |
| Video y fotos sin derechos | Medio | Confirmar derechos (#56). |

---

## 7. Pagos: qué hace falta

**Para empezar (sin pasarela):**
- Monto de la visita (por defecto US$30 en el código).
- Datos de pago: pago móvil y transferencia de Rocca.
- Regla: el equipo confirma la referencia en Odoo y agenda.

**Si después se quiere automatizar:** VEX Pay publica 3,5 % + US$0,25 por cobro de pago móvil o transferencia, sin mensualidad. Con la cuenta sin verificar solo permite US$100 en total; para cobrar de forma regular pide cédula con selfie, RIF y cuenta a nombre del negocio. [S6]
- Con US$30 por visita: comisión de US$1,30; Rocca recibe US$28,70.
- Es un precio del proveedor, no verificado de forma independiente.
- Recomendación: no integrar ninguna pasarela antes de las primeras 10 visitas pagadas.

**Lista de solicitud a Rocca (pagos):** cuenta de pago móvil, cuenta de transferencia, RIF, y quién confirma los pagos.

---

## 8. Propuesta de copy de la home (para aprobar)

Todo lo entre corchetes lo llena Rocca. No inventar cifras.

- **Titular:** "Ingeniería y construcción con criterio técnico."
- **Subtítulo:** "Diseño, ingeniería, construcción y remodelación para viviendas y espacios comerciales en [ciudad]."
- **Botón principal:** "Solicitar cotización" → `#cotizar`.
- **Botón secundario:** "Escríbenos por WhatsApp" (solo si hay número aprobado).
- **Franja de confianza:** "[X] años · [N] obras ejecutadas · [ciudad]" (solo cifras reales; si no existen, no mostrar).
- **Servicios:** los 4 de `SERVICES` (ya redactados).
- **Proceso:** los 4 pasos de `PROCESS` (ya redactados).
- **Portafolio:** solo con obras reales. Si no hay, no mostrar la sección.
- **Preguntas frecuentes:** las 5 de `FAQ` (ya redactadas).

## 9. Solicitud de contenido a Rocca

1. **Fotos de obras reales** (6 a 8): residencial, comercial, industrial y remodelación antes/después. Horizontales, mínimo 2000 px en el lado largo, sin marca de agua. Con permiso de publicación.
2. **Foto de hero:** una obra terminada, horizontal, mínimo 2000 px.
3. **Logo:** SVG o PNG de al menos 1000 px, fondo transparente.
4. **Textos:** nombre legal, ciudad, años de experiencia, número de obras (solo si son ciertas).
5. **Canales:** número de WhatsApp (dedicado) y cuenta de pago.
6. **Privacidad:** responsable de datos, fines y plazos (ticket #69).
7. **Aprobación del copy de la sección 8.**

---

## 10. Decisiones que necesito de Frank

1. ¿Quitamos ya el portafolio de demostración en producción? (recomiendo sí)
2. ¿La visita se cobra antes de agendar? ¿Monto y método?
3. ¿Dónde vive el Odoo de Rocca: cuenta de sendo (hoy) o cuenta de Rocca (la decisión documentada)?
4. ¿Probamos un lead de prueba en el CRM de producción esta semana? (lo marco "PRUEBA" y lo borro después)
5. ¿Qué entiendes por "profit"? Supuse: que Rocca empiece a cobrar a sus clientes con la web. Si es que sendo cobre a Rocca por la plataforma, ese acuerdo depende de la firma (#22) y aún no hay precio aprobado.

---

## Fuentes
- [S1] Instagram private replies: https://developers.facebook.com/documentation/instagram-platform/private-replies
- [S6] VEX Pay, precios y comisiones (actualizado 12 nov 2026): https://vexpay.app/precios
