# UAT · Página de pago Rocca (sandbox)

URL: `https://ci.roccaingenieria.com/pay/?p=visita&lead=demo-wa`
Ventana: Chrome normal, escritorio 1440×900 y móvil 390×844.
Cada caso: captura de cada paso (`C:\Users\frank\e2e\shots\`), resultado esperado y resultado real.

## 1. Flujo feliz

| # | Caso | Esperado |
|---|------|----------|
| 1.1 | Abrir el enlace con lead | Paso 1 con nombre y contacto precargados, sin scroll en escritorio |
| 1.2 | Continuar sin nombre o sin correo | Mensajes en campos; no avanza |
| 1.3 | Continuar con datos válidos | Pasa a "Paga tu visita" |
| 1.4 | Barra de progreso en paso 2 | Misión 1 llena; misión 2 vacía (no se llena hasta pagar) |
| 1.5 | VEX Pay, pago móvil de prueba | Se abre ventana nueva; "Simular pago recibido" confirma; sale ROCCA-xxxx |
| 1.6 | PayPal, tarjeta de prueba `4012888888881881` | Formulario de tarjeta ocupa el bloque; pagado; sale ROCCA-xxxx |
| 1.7 | Tras pagar | Check verde animado, "¡Éxito! Tu pago ha sido procesado", botón Continuar aparece después |
| 1.8 | Continuar | Paso de fecha: ciudad, dirección, calendario |

## 2. Errores de tarjeta en VEX (checkout alojado, método Tarjeta)

Tarjetas de prueba documentadas por VEX (modo Test, cualquier vencimiento futuro, CVV cualquiera, PIN `1234`).
Mensaje esperado en el checkout de VEX y en Rocca (`err2`).

| Tarjeta | Escenario | Código | Mensaje esperado en Rocca |
|---------|-----------|--------|---------------------------|
| 4242424242424242 | Aprueba (crédito) | — | Pago confirmado |
| 4000056655665556 | Aprueba (débito) | — | Pago confirmado |
| 4000000000009995 | Fondos insuficientes | G51 | "Tu tarjeta no tiene fondos suficientes. Prueba con otra tarjeta o paga con pago móvil." |
| 4000000000005506 | PIN incorrecto | G55 | "El PIN de tu tarjeta es incorrecto. Revísalo e intenta de nuevo." |
| 4000000000000382 | PIN agotado | G38 | "Tu tarjeta está bloqueada por demasiados intentos de PIN. Comunícate con tu banco." |
| 4000000000000069 | Vencida | G54 | "Tu tarjeta está vencida. Prueba con otra tarjeta." |
| 4000000000000366 | Restringida | G36 | "Tu tarjeta no permite este tipo de pago. Prueba con otra tarjeta o con pago móvil." |
| 4000000000000580 | Transacción no permitida | G58 | igual que G36 |
| 4000000000009987 | Tarjeta perdida | G41 | "Tu banco no autorizó esta operación. Comunícate con tu banco." |
| 4000000000009979 | Tarjeta robada | G43 | igual que G41 |
| 4100000000000019 | Sospecha de fraude | G59 | igual que G41 |
| 4000000000000002 | Banco pide confirmar | G02 | "Tu banco necesita confirmar esta operación. Comunícate con tu banco." |
| 4000000000000119 | Falla del banco | G96 | "Tu banco no respondió. Intenta de nuevo en unos minutos." |
| 4000000000000689 | Respuesta tardía | G68 | igual que G96 |
| 4000000000000259 | Aprueba y luego contracargo | — | Pagado; el contracargo no se muestra al cliente |

Notas:
- Cualquier otro código no mapeado debe mostrar el genérico: "Ha ocurrido un error. Intenta nuevamente más tarde."
- Tras un rechazo, el cliente debe poder reintentar dentro de VEX sin perder la visita.
- 429 `CARD_VELOCITY_BLOCKED`: tras 3 tarjetas distintas fallidas en 24 h, VEX bloquea. Usar un `cardHolderId` distinto por corrida; el genérico aplica.
- Verificar en la captura qué ve el cliente: si el mensaje de VEX aparece en su checkout y el de Rocca en la página.

## 3. Errores de PayPal

| Escenario | Cómo provocarlo | Esperado |
|-----------|-----------------|----------|
| Tarjeta rechazada (`INSTRUMENT_DECLINED`) | Nombre del titular con `CCREJECT-` (sandbox PayPal) | "Tu tarjeta fue rechazada. Prueba con otra o paga con tu cuenta PayPal." |
| Otro error de captura | Cualquier otro fallo | "Ha ocurrido un error. Intenta nuevamente más tarde." |
| Cerrar la ventana de PayPal | Cancelar en el popup | Vuelve a los métodos sin mensaje de error; sin overlay pegado |
| Pago con cuenta PayPal | Iniciar sesión en el sandbox del comprador | Pagado |

## 4. Volver de VEX y recargar (restauración)

| # | Caso | Esperado |
|---|------|----------|
| 4.1 | Recargar en paso 2 sin haber pagado | Vuelve al paso 2 con datos del paso 1 |
| 4.2 | Pagar en VEX; el checkout de VEX redirige con "Continuar" | Cae en `/pay/?p=visita&v=<visita>`, no en la home; muestra "Pagado" con referencia |
| 4.3 | Abrir el enlace de la visita pagada de nuevo | Muestra "Pagado", no pide pagar otra vez |
| 4.4 | Cerrar VEX sin pagar y volver a la página original | Sigue en paso 2; puede reintentar |
| 4.5 | Enlace con `lead` nuevo | Ignora la visita guardada y empieza de cero |

## 5. Visual (escritorio y móvil)

| # | Qué revisar | Criterio |
|---|-------------|----------|
| 5.1 | Sin scroll de página en escritorio 1440×900 | `document.documentElement.scrollHeight <= innerHeight` |
| 5.2 | Resumen sin scroll propio | Sin barra de scroll dentro de la tarjeta azul |
| 5.3 | Botones de PayPal a todo el ancho del bloque | Iframe ≈ ancho del panel |
| 5.4 | Calendario legible | "Libre" en naranja oscuro; "Ocupado" en gris con franjas |
| 5.5 | Móvil: resumen debajo del formulario | El primer bloque visible es el formulario |
| 5.6 | Móvil: calendario detrás del botón | Sin calendario hasta tocar "Ver horarios disponibles" |
| 5.7 | Textos legibles | Sin texto gris claro sobre blanco en pasos y pastillas |

## 6. Calendario y reserva

| # | Caso | Esperado |
|---|------|----------|
| 6.1 | Navegar a 3 meses | Desde hoy hasta 3 meses; no más allá |
| 6.2 | Elegir horario libre | Pastilla "Elegido" en la tarea "Agenda el día" |
| 6.3 | Reservar el mismo horario desde otra visita | "Ese horario acaba de ocuparse. Elige otro." |
| 6.4 | Evento en Odoo | Aparece "Visita técnica · nombre" a la hora elegida |

## Registro de resultados

| Fecha | Caso | Resultado | Captura | Bug |
|-------|------|-----------|---------|-----|
| | | | | |
