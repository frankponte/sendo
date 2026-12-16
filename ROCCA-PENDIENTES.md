# Rocca · Pendientes (página de pago y flujo)

Estado al cierre: `master` de `frankponte/sendo` tiene la página de pago (commit `90ea99a`).
`sendo-init` (`feat/rocca-poc`) NO está mergeada a `main`: divergen (43 vs 44 commits). Decidir antes de mergear.

## Dónde está todo
- Página: `rocca-mockups/site/index.html` (estática, sin build). Backend: `rocca-mockups/backend/app.py`.
- Despliegue actual (CI, `i-08b50520aebfe73a5`, cuenta Rocca `053454898095`, perfil AWS `rocca`):
  1. `tar` de `site/` + `backend/` → `s3://rocca-migration-transit-053454898095/modules/pay-vNN.tgz`.
  2. En CI: el script `/tmp/pay6.sh` (plantilla con `pay-vNN`) descomprime en `/var/www/pay/` y `/opt/pay-test/app.py`, reinicia `pay-test`.
  3. Enviar por SSM con `AWS-RunShellScript` (script en base64, nunca comillas anidadas en el comando).
- Configuración secreta en `/etc/pay-test.env` del CI (no en el repo): `VEX_KEY`, `PP_ID`, `PP_SECRET`, `ODOO_LOGIN`, `ODOO_DB`, `ODOO_KEY`, `SMTP_*`, `ROCCA_ENV=ci`. Fuentes en SSM: `/rocca-ci/vexpay/api-key`, `/rocca-ci/paypal/*`, `/rocca-ci/mail/smtp-password`.
- Odoo CI: contenedor `rocca-ci-odoo-1`, base `rocca_ci`, usuario de servicio `pagos-servicio@roccaingenieria.com` (grupo "Pagos Rocca (servicio API)", clave API de 700 días). Calendario: evento semanal "Disponible · visitas técnicas" lun-vie 10–16 (editable en Odoo).
- AWS: si falla con `TokenRetrievalError`, `aws sso login --profile rocca --no-browser` (requiere aprobación en el navegador).
- Pruebas: navegador de pruebas en `C:\Users\frank\e2e\` (Chrome visible, CDP, `lib.mjs`). NO usar el navegador de wmux.
- UAT: `ROCCA-UAT-PAGO.md`. Tickets: `frankponte/sendo-init` #69, #70, #71.

## Hecho (resumen)
- Pago VEX (bolívares) y PayPal (USD) en sandbox, de punta a punta: ROCCA-0006 (VEX), ROCCA-0007 (PayPal tarjeta), ROCCA-0008/0009 (VEX).
- Regreso desde VEX a `/pay/?p=visita&v=<visita>` y restauración (localStorage + `/pay/api/resume`).
- Errores: mensajes específicos para VEX (G51, G55, G38, G54, G36/G58, G41/G43/G59, G02, G96/G68) y PayPal (INSTRUMENT_DECLINED); resto genérico.
- Teléfono con selector de país (intl-tel-input@24, como la home), validación 7–15 dígitos.
- Cédula/RIF con prefijo V/E/J/G/P en una caja.
- Términos: enlace subrayado que abre un modal (borrador).
- Reserva de calendario: crea `calendar.event` en Odoo y revalida choque de horarios.
- Correo de confirmación (SMTP purelymail vía odooci@): en CI solo a `@roccaingenieria.com` con prefijo `[CI]`.
- Layout: bloque azul (monto/subtotal) + "Completa tus datos / Paga la inspección / Agenda el día" a la derecha; formulario a todo el ancho; sin scroll en escritorio (1214×841 probado por el usuario, con ajustes).

## Pendientes (por prioridad)
1. **Revisión móvil** (390×844): el usuario pidió revisarla. Pendiente desde ayer. Revisar: resumen debajo del formulario, calendario detrás de "Ver horarios disponibles", botones de PayPal, selector de país.
2. **Recorrido UAT completo con capturas** (`ROCCA-UAT-PAGO.md` secciones 2, 3, 5, 6):
   - tarjetas de error de VEX (G51, G55, etc.) y sus mensajes;
   - PayPal con nombre `CCREJECT-` (INSTRUMENT_DECLINED);
   - cancelar el popup de PayPal y volver sin overlay pegado.
3. **Botón de PayPal con diseño propio**: el amarillo y el de tarjeta son del iframe de PayPal; el usuario decidió vivir con ello por ahora.
4. **Idioma de PayPal**: los botones salen en inglés en sandbox. Ajustar con `locale` si se quiere español.
5. **CRM (#70)**: lead → "Listo para pagar" o apertura del enlace → generar pago con datos del lead → agendar en calendario → etapa "Visita agendada".
6. **Odoo (#69)**: registrar pagos en Odoo (USD con PayPal, Bs con VEX; moneda VES y tasa BCV en Odoo), oportunidad enlazada a la visita.
7. **Ingeniero asignado y encuesta (#71)**: mostrar "Tu inspección fue asignada a X", recordatorio a ~50 min, encuesta post-visita.
8. **Política en `roccaingenieria.com/policy`**: hoy esa ruta devuelve la home (SPA). Crearla requiere cambio en la web de Rocca (fe-rocca) y publicación en producción: confirmar antes.
9. **Datos legales** en el texto de términos (`[...]` en el modal): razón social y RIF, correo de privacidad, política de reembolso. Borrador: revisión legal de Rocca.
10. **Logo de VEX** en el botón: confirmar con VEX que pueden permitir su uso.
11. **Sincronización de sendo-init** con `main`: decidir (divergen).
12. **Limpieza**: el submódulo `sendo-init` aparece modificado en el repo raíz de `sendo`. Revisar. Y `ROCCA-PENDIENTES.md` es este archivo: actualizarlo al cerrar cada punto.

## Lecciones de esta sesión
- Revisar capturas de cada paso antes de decir que "quedó" (no solo el código).
- Comillas en comandos SSM: usar scripts en base64; los comandos largos con `'` al final rompen el shell.
- Cambios de estilo en PayPal: el iframe fija su tamaño al dibujarse; el borde es del iframe.
