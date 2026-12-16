# Rocca · Pago: matriz de escenarios por canal

Fecha: 15 dic 2026. Alcance: la vista de pago (`/pay/?lead=…`) y lo que se pide en cada canal.

## Reglas

1. **Básicos antes de pagar.** Nadie ve la vista de pago sin:
   - servicio que necesita,
   - nombre y apellido,
   - cédula o RIF (para la factura),
   - al menos un contacto: WhatsApp o correo.
   Esto se cumple en la página **y** en el servidor (la sesión de pago exige una visita con básicos).
2. **Nada se pide dos veces.** Todo lo que ya sabemos sale prellenado y editable.
3. **Dirección al agendar, no antes de pagar.** Razón: la visita se paga antes de elegir fecha, y la dirección solo hace falta para programar. Pedirla antes agrega fricción a quien todavía no decide. Se pide en el paso de fecha, junto con la ciudad, solo si falta.
4. **Sin captcha por ahora.** La página solo crea una visita con datos mínimos, el servidor valida cada campo, y el WAF de producción ya limita peticiones por IP. Si aparece spam, se agrega.

## Matriz

| Canal | Ya llega (no se pregunta) | Se pide antes de pagar | Se pide al agendar | Prefill desde el lead |
|---|---|---|---|---|
| **Instagram** (comentario con palabra clave o DM) | Usuario de IG, nombre visible del perfil, texto del comentario (servicio por palabra clave) | Nombre y apellido (si el perfil no lo tiene), cédula o RIF, **WhatsApp o correo** (IG no entrega contacto) | Ciudad y dirección | `inbox_contact_ref`, `rocca_service`, nombre |
| **WhatsApp** | Número (verificado por WhatsApp), nombre del perfil, servicio (de la conversación) | Nombre y apellido, cédula o RIF, correo (recomendado: factura y .ics) | Ciudad y dirección | `phone`, `contact_name`, `rocca_service` |
| **Correo** (ventas@) | Correo, nombre del remitente, servicio (si está en el mensaje) | Nombre y apellido, cédula o RIF, **WhatsApp** (recomendado) | Ciudad y dirección | `email_from`, `contact_name`, `rocca_service` |
| **Formulario de la web** | Nombre, WhatsApp, correo, servicio, ciudad, dirección, descripción | Cédula o RIF, tipo (persona natural o empresa), razón social si es empresa | Dirección solo si no la dio | todos los campos del lead |
| **Cliente existente** (anticipo de obra) | Todo el expediente | Nada, salvo confirmar datos de facturación | No aplica | expediente completo |

## Lo que falta en el modelo de datos (Odoo)

- `crm.lead` no tiene **cédula o RIF** ni **tipo de persona** (natural o jurídica). Hay que agregar `rocca_rif` y `rocca_person_type`.
- `crm.lead` no tiene **razón social** (se usa solo si es empresa). Agregar `rocca_company`.
- El formulario de la web tampoco pide cédula o RIF ni tipo de persona. Hay que agregarlos ahí para que el lead ya llegue completo.

## Flujo de la vista de pago

1. **Tu solicitud** (resumen a la izquierda, siempre visible): muestra lo que ya tenemos. Cada dato tiene "Editar". Si falta un básico, la columna derecha pide solo ese dato. Si ya está todo, pide confirmar.
2. **Pago**: solo se abre con básicos completos. "Volver a mi solicitud" permite cambiar cualquier dato.
3. **Fecha** (solo visitas): pide ciudad y dirección si faltan, y luego el horario.

## Casos de prueba

- Lead de Instagram con solo servicio y nombre de perfil: la vista pide nombre completo, cédula o RIF y un contacto. No pide servicio.
- Lead de WhatsApp con número y nombre: pide nombre completo, cédula o RIF y correo opcional.
- Lead de la web completo, salvo cédula o RIF: pide solo cédula o RIF y tipo de persona.
- Cliente existente con anticipo: no pide nada en el paso 1; va directo a pagar.
- Enlace sin lead (directo): pide todo, en el mismo orden.
- Intento de pagar sin básicos (llamada directa a la API): el servidor responde 409.
