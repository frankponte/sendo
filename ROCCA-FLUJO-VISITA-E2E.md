# Rocca · Flujo de visita de punta a punta

Fecha: lunes 14 dic 2026. Diseño para construir ya, con los puntos pendientes enchufables después.

---

## 1. Flujo (email primero; no depende de Meta)

```
Lead entra (formulario, /instagram, correo)
  └─► Odoo crea el lead          estado: pendiente_datos → por_pagar
  └─► Correo inmediato: "Recibimos tu solicitud" + enlace /visita/<token>
        │
        ▼
  Página /visita/<token>  (en roccaingenieria.com)
        ├─ Opción A: pagar con VEX Pay (checkout embebido, sin salir del sitio)
        └─ Opción B: pago móvil o transferencia + referencia (reporte manual)
        │
        ▼
  Pago confirmado  (webhook de VEX, o confirmación manual del equipo)
        estado: pagada
  └─► Correo: "Pago recibido. Elige tu horario" + enlace /visita/<token>/agenda
        │
        ▼
  Página /visita/<token>/agenda
        └─ Lista solo los horarios que Rocca preaprobó y que siguen libres
        └─ El cliente elige → reserva atómica (un horario, una persona)
        │
        ▼
  Evento en el calendario de Odoo (con el lead como asistente)
  estado: agendada
  └─► Correo de confirmación con .ics
  └─► Recordatorio 24 h antes (una sola vez)
        │
        ▼
  Visita realizada → lead avanza a propuesta (fuera de este flujo)
```

Los estados ya existen en `rocca_visit.py`: `pendiente_datos`, `por_pagar`, `pago_reportado`, `pagada`, `agendada`. Solo falta conectar las transiciones.

## 2. Decisiones de UX

| Decisión | Motivo |
|---|---|
| **Pagar antes de elegir horario** | Los horarios son de Rocca. Reservar sin pago genera ausencias. Es lo ya decidido en el handoff. |
| **El enlace de pago llega en el primer correo** | Una sola comunicación con la acción. Evita dos mensajes seguidos. |
| **Mientras espera el pago: un recordatorio a las 24 h** | Suficiente. Después, el equipo decide si escribe. Sin más automatizaciones. |
| **Enlace válido 14 días** | Sin límite, se acumulan enlaces viejos. Se puede reenviar desde Odoo. |
| **Horarios como lista, no como calendario libre** | El cliente solo ve lo que Rocca aprobó. Evita citas en horas que no pueden cumplir. |
| **Pago manual y VEX comparten el mismo estado** | Si VEX cae o no está listo, el flujo sigue funcionando. |

## 3. Piezas y su estado

| Pieza | Estado hoy | Depende de |
|---|---|---|
| Lead desde formulario → Odoo | Código listo (`rocca_inbox`), en la rama `feat/inbox-agent-flow` | Subir a `main` |
| Correo de confirmación con enlace | Por construir (Odoo mail) | Correo saliente de Odoo (`noreply@`) |
| Página `/visita/<token>` | Por construir (React o plantilla de Odoo) | Decidir React o Odoo |
| Reporte de pago manual | Modelo listo, sin formulario | Ninguna |
| Checkout VEX embebido | Por construir (adaptador) | Cuenta VEX en **modo prueba** (no necesita KYB) |
| Webhook de pago | Por construir (con verificación de firma) | Igual que arriba |
| Horarios preaprobados | Por construir (modelo `rocca.visit.slot`) | Lista de horarios de tu hermano |
| Agenda con reserva atómica | Por construir | Horarios |
| Evento en calendario + .ics | Parcial (`action_rocca_confirm_payment`) | Ninguna |
| WhatsApp (confirmación, recordatorio) | Ruta enchufable, `dry_run` | Número verificado y Meta |
| Instagram (comentario → respuesta privada) | Por construir | Meta |

## 4. Orden de construcción

**Fase A · sin dependencias externas (esta semana y la siguiente)**
1. Modelo de horarios y pantalla de agenda, con datos de prueba.
2. Página `/visita/<token>` con pago manual (datos bancarios + reporte de referencia).
3. Correos: confirmación con enlace, pago recibido con enlace de agenda, confirmación con .ics, recordatorio 24 h.
4. Pruebas e2e en CI: lead → pago manual → horario → evento → correos.

**Fase B · con cuenta VEX en modo prueba**
5. Adaptador VEX: sesión de checkout (en servidor), `clientSecret` al navegador, iframe en `roccaingenieria.com` (`allowedOrigins`).
6. Webhook con verificación de firma e idempotencia. Prueba con "Simular pago recibido" del sandbox.
7. Mismas pruebas e2e, con pago simulado.

**Fase C · cuando haya KYB y migración**
8. Claves live de VEX, registro del webhook en la URL definitiva.
9. Prueba real con un pago de US$1 (con Rocca), luego apagar la prueba.

**Fase D · Meta**
10. Canal WhatsApp y comentarios de Instagram conectados al mismo estado. Sin cambios en el flujo.

## 5. Criterio de "funciona e2e"
Un lead de prueba, sin intervención manual, pasa por: formulario → correo con enlace → pago (manual o sandbox) → horario elegido → evento en calendario de Odoo → correo con .ics. Y no se puede reservar el mismo horario dos veces.

## 6. Pendientes que no bloquean la construcción
- Precio de la visita (US$30 por defecto) y si se descuenta del proyecto si contratan.
- Política de cancelación y devolución: se necesita antes de cobrar en vivo.
- Lista de horarios de tu hermano.
- Texto de privacidad con VEX Pay como encargado del tratamiento (C2P pide cédula y teléfono).

## Fuentes
- [S49] VEX Pay, checkout embebido con `allowedOrigins`: https://docs.vexpay.app/browser-checkout
- [S47] VEX Pay, pasos de integración (claves de prueba, webhooks, idempotencia): https://docs.vexpay.app/integration-path
- [S54] SEIF (RIPEI), acceso anticipado: https://www.pagosripei.com/seif
- [S52] Seif, pago móvil validado (activación por comercio): https://docs.seif.pagosripei.com/api/pago-movil
- [S50] Pabilo, verificación de pagos: https://pabilo.app/blog/como-integrar-pabilo
- [S53] WhatsApp Cloud API, inicio rápido: https://developers.facebook.com/documentation/business-messaging/whatsapp/get-started
