# Rocca · Prioridades: AWS propia, Meta y pagos

Fecha: lunes 14 dic 2026. Complementa `ROCCA-ESTADO-ROADMAP-2026-12-14.md`.

---

## 1. Veredicto

Las tres son prioridad, pero **no en el mismo orden ni al mismo tiempo**. El orden que recomiendo depende de dos hechos:

- La configuración de Meta (webhooks, URL de callback, secretos) y la de pagos (webhooks) apuntan al dominio y a la cuenta donde vive Odoo. Si migramos Odoo después de configurarlas, hay que reconfigurarlas.
- La migración es el riesgo más alto para la operación: mueve la base de datos de producción con leads reales.

| # | Prioridad | Qué hacer | Cuándo |
|---|---|---|---|
| 1 | **Cuenta AWS de Rocca** | Rocca crea la cuenta **hoy** (trámite y tarjeta). Migración de Odoo con ventana de corte **después** de la primera semana de ventas. | Cuenta: esta semana. Migración: semanas 2–3 de enero. |
| 2 | **Meta (WhatsApp e Instagram)** | Trámite de verificación de Rocca **hoy** (es lo más lento). Configuración en código **después** de la migración. Primero comentarios de Instagram, luego WhatsApp. | Trámite: esta semana. Código: después de la migración. |
| 3 | **Pasarela de pago** | **No** es requisito para empezar. Cobro manual con referencia confirmada por el equipo. Agregador (con webhook) después de 10 visitas pagadas, con dos cotizaciones por escrito. | Manual: ya. Agregador: febrero, si hay volumen. |

Recomendación de fondo: **comprar el riel de pago, construir solo el pegamento** (Odoo + webhook). No construir cobros bancarios directos ahora.

---

## 2. AWS propia para Rocca

### Estado conocido
- Odoo de producción, CI y la web de Rocca corren en la cuenta de sendo (`961341521204`), según `direccion.md` y el handoff. **No lo confirmé en el devbox**: el SSO de AWS expiró y no hice login sin tu aprobación.
- `roccaingenieria.com` usa nameservers de Route 53 (`awsdns`). No sé en qué cuenta está la zona ni quién es el registrador. Hay que verificarlo.
- Tickets: #20 (decidir cuenta), #21 (dominio a nombre de Rocca), #24 (migrar POC), #26 (Odoo de producción en la cuenta de Rocca), #19 (ensayo export→restore), #30 (respaldos probados).

### Decisión que hay que tomar: cuenta independiente o AWS Organizations
- **Recomendación: cuenta independiente (standalone) a nombre de Rocca**, con su correo, su tarjeta y su facturación. sendo entra con un acceso delegado (Identity Center o rol entre cuentas).
- Motivo: la documentación exige que la cuenta y el dominio sean de Rocca (`tenant-exit.md`, `proposals/rocca.md`). En una organización con facturación consolidada, la factura la paga la cuenta de gestión, que sería de sendo.
- Las Organizations dan control central y guardrails, pero no cumplen ese requisito. Se pueden añadir después si sendo gestiona varios clientes.

### Riesgo principal: la tarjeta
- AWS acepta tarjetas Visa, Mastercard y American Express emitidas por el banco del titular, según el vendedor de la cuenta [S27]. No aparece Venezuela como país con medios de pago específicos.
- Un hilo de foro (solo vi su título en búsqueda, no pude leerlo) pregunta si las tarjetas venezolanas están bloqueadas para AWS [S24]. Es un indicio, no una política oficial.
- **Prueba antes de planificar:** que Rocca intente registrar la cuenta con la tarjeta que usaría. Si falla, la alternativa es una tarjeta internacional de la empresa o un método que AWS acepte para su país.

### Pasos
1. **Decisión:** cuenta independiente (tú confirmas). Ticket #20.
2. **Rocca:** crear la cuenta con correo corporativo y tarjeta probada. Activar MFA en la cuenta raíz. Presupuesto con alerta.
3. **Acceso de sendo:** Identity Center asignado a una cuenta de administración, con registro de accesos. Sin claves de acceso en el repo.
4. **Dominio:** crear la zona de `roccaingenieria.com` en la cuenta de Rocca y cambiar los NS en el registrador. TTL bajo los días previos.
5. **Infra:** `infra/envs/rocca-prod` con OpenTofu (módulos `static-site`, `proxy-site`, EC2 + Postgres). Costo estimado ~US$30–35/mes (`proposals/rocca.md`, no recalculado).
6. **Ensayo:** restaurar un respaldo de producción en la instancia nueva. Sin esto no se hace el corte (#19, #30).
7. **Corte:** fin de semana, con ventana acordada. Congelar escrituras, dump + filestore, restaurar, cambiar DNS, probar login, formulario, `/rocca/lead` y webhook.
8. **Después:** conservar la instancia vieja y el respaldo 30 días. Borrar la copia de producción en CI (#65).

### Tiempo
- Cuenta: 1–2 semanas, depende de Rocca y del antifraude de AWS. Precedente: el registro de `frankponte.com` fue bloqueado por el antifraude de AWS (Fase 0 del roadmap).
- Ingeniería: 1–2 semanas, incluido el ensayo.
- Ventana de corte: **semanas 2–3 de enero**, fuera de feriados.

---

## 3. Meta: WhatsApp e Instagram

### Reglas que cambian el diseño (verificadas en Meta)
- **Límite sin verificar:** un portafolio nuevo puede escribir a **250 números únicos por 24 h** fuera de la ventana de atención. Sube a 2.000 con verificación del negocio o con 2.000 mensajes entregados con plantillas de buena calidad en 30 días [S39].
- **Cobro:** desde julio 2025, Meta cobra **solo por mensaje entregado**, según categoría y país del destinatario. No cobra los mensajes que envía el usuario [S35]. **La tarifa para Venezuela no la verifiqué:** hay que leerla en la tabla de tarifas de Meta antes de fijar precios.
- **Ventana de 24 h:** solo se responde con texto libre dentro de 24 h del último mensaje del cliente. Fuera de esa ventana se necesitan plantillas aprobadas [S35].
- **Comentarios de Instagram:** una **sola** respuesta privada por comentario, dentro de **7 días**. Un seguimiento solo si la persona responde, dentro de 24 h [S1].

### Estado del código
| Pieza | Estado |
|---|---|
| Webhook de Meta con firma obligatoria | Hecho (`rocca_inbox`, `test_inbox_webhook.py`). En `feat/inbox-agent-flow`, no en `main`. |
| Parser de Instagram | Hecho. |
| Envío real de WhatsApp | **No.** `dry_run=1`. |
| Envío de Instagram | **No.** `_meta_send_instagram` no existe. |
| Comentarios → respuesta privada → lead | **No existe.** Es nuevo. |
| Conexión desde Odoo ("Conectar") | No (ticket #67). |
| Plantillas aprobadas | No. |

### Orden recomendado
1. **Hoy:** Rocca inicia la verificación del negocio, crea el Business Manager y prepara su RIF, su registro y su representante. Publicar la página de privacidad en `roccaingenieria.com` (la exige Meta).
2. **Después de la migración a AWS de Rocca:** crear la app de Meta con la URL final del callback (`portal.roccaingenieria.com/meta/webhook`), y guardar el verify token y el app secret en SSM y Odoo. Así no hay que rehacer nada.
3. **Primero:** comentarios de Instagram → lead → respuesta privada con enlace a `/instagram`. No necesita número nuevo. Palabra clave obligatoria (sin palabra clave no hay mensaje, para evitar spam y bloqueos).
4. **Después:** WhatsApp con respuesta de texto dentro de 24 h, plantillas para el seguimiento, y el envío real (quitar `dry_run`).
5. **Al final:** botón "Conectar" desde Odoo (#67).

### Opinión sobre "comentarios → leads"
Es lo de mayor valor para Rocca por el tráfico de Instagram. Pero: no respondas a todos los comentarios ni escribas a quien no pidió nada. Usa palabra clave, un mensaje por persona y deja claro que el mensaje es automático. Eso también protege la cuenta.

---

## 4. Pagos en Venezuela: investigación, build vs buy

### Lo que no se puede
- **Stripe:** según un directorio de terceros, no admite negocios constituidos en Venezuela [S13]. No pude leer la lista oficial de países de Stripe (la página `stripe.com/global` no la muestra), así que hay que confirmarlo con Stripe antes de descartarlo del todo.
- **Odoo con Stripe/PayPal:** técnicamente existen en Odoo 20 [S29], pero dependen de la disponibilidad del proveedor, no de Odoo.

### Opciones
Fuentes de precios: VEX Pay publica su tabla [S6]; los demás no publican tarifas. La comparación de VEX Pay (S16) la escribe el propio VEX, así que está sesgada.

| Opción | Costo para el comercio | Confirmación de pago | Requisitos | Riesgos | Veredicto |
|---|---|---|---|---|---|
| **Manual** (pago móvil o transferencia + referencia, confirmada por el equipo en la app bancaria) | US$0 | Manual | Cuentas de Rocca | Comprobantes falsos: la estafa más común es la captura editada [S22] | **Empezar ya.** |
| **VEX Pay** (agregador) | Pago móvil y transferencia: **3,5 % + US$0,25** por cobro, sin mensualidad [S6] | Automática por webhook | Cuenta de negocio verificada (RIF J, cuenta de cobro a nombre de la empresa, contrato, declaración jurada) | Ver sección de riesgos de VEX abajo | **Candidato principal** si se decide automatizar. |
| **Instapago** | No publicado. Cobra mensualidad recurrente según [S16]. | Automática (pago móvil, Zelle) | Cuenta en banco aliado; el plugin de WooCommerce se cerró en 2025 | Costo mensual; sin tarifa pública | Cotizar. |
| **Mega Soft** | No publicado | Automática | Orientado a personas jurídicas; aprobación bancaria | Pensado para cadenas con cajas | Cotizar solo si hay cajas físicas. |
| **SPIDI** | No publicado. Se negocia. | Automática, webhook | Cuenta en banco; certificación para API en producción | API con reunión de certificación | Cotizar. |
| **Ubii Pagos** | No publicado | Automática | Afiliación con banco para punto de venta | Cobros de punto de venta | Menos relevante. |
| **Cobro directo C2P con un banco** (construir) | Techo del BCV: **2,00 %** (otro banco) o **1,75 %** (mismo banco), mínimo Bs 14 [S22] | Automática | Afiliación con el banco, cuenta jurídica, certificación técnica [S7] | Meses de trámite; cada banco es distinto; límites diarios por banco | **No ahora.** Solo si el volumen lo justifica. |
| **Binance Pay** (merchant) | No publicado | Automática | Verificación de empresa y acuerdo | Recibe cripto, no bolívares; el cliente necesita cuenta Binance [S16] | Solo para clientes que ya tengan cripto. |
| **PayPal** | Comisión más alta para cuentas de Venezuela [S16] | Automática | Cuenta PayPal | No cobra en bolívares, no retira a bancos de Venezuela [S16] | No para clientes locales. |

### Comparación para una visita de US$30
- **Manual:** US$0, pero tiempo del equipo para verificar cada pago.
- **VEX Pay:** US$1,30 (3,5 % = US$1,05, más US$0,25), es decir **≈4,3 %** efectivo. Rocca recibe US$28,70.
- **Cobro directo con banco:** techo de 2 % ≈ US$0,60 con el tipo de cambio de ejemplo de VEX (Bs 880/$; no verificado). Es más barato, pero exige afiliación y certificación.
- Hay una **contradicción** entre fuentes: finanzasve cita la Gaceta Oficial Extraordinaria 7.073 (vigente desde 22 sep 2026) [S22]; Tecnolink cita la Gaceta 43.427 (31 jul 2026) [S7]. Verificar en el BCV antes de citarlo.

### Pros y contras de un agregador (tipo VEX Pay) frente a construir todo
**A favor**
- Confirmación automática por webhook: el equipo no revisa capturas.
- Sin mensualidad (VEX Pay). Sin certificación bancaria.
- Sin PCI DSS si el cobro sale de su página (PCI aplica si cobras tarjetas en tu propio formulario [S9]).
- Sendo **no toca el dinero de Rocca**. Eso evita que sendo quede como intermediario de pagos, con sus obligaciones.

**En contra**
- **Riesgo de contraparte (VEX):** no es banco. Recibe el dinero en "cuentas operadas por VEX Pay" y lo libera cuando el banco confirma. Puede retener, revertir y pausar pagos. Los contracargos se descuentan del saldo, y el saldo puede quedar negativo [S9].
- **Responsabilidad limitada:** VEX responde, como máximo, por las comisiones de los tres meses anteriores al hecho [S9].
- **Cambios unilaterales:** pueden cambiar tarifas con aviso, y los términos cambian (nueva versión aplicable desde 2 ene 2027 para cuentas anteriores a 24 nov 2026) [S9].
- **Límites por nivel:** nivel 0 solo permite US$100 en total. Nivel 1: US$100 por venta y US$500 al mes. Para cobrar visitas de US$30 de forma regular, Rocca necesita nivel 1 (cédula con selfie, RIF, cuenta a nombre de la empresa) [S6, S9].
- **Obligaciones fiscales del vendedor:** Rocca es responsable de facturación, IVA, ISLR e IGTF; VEX no emite facturas [S9].
- **Datos personales:** el cobro C2P requiere cédula y teléfono del cliente. Hay que añadir al proveedor en el texto de privacidad (`docs/privacy.md`).
- **Dependencia de un proveedor pequeño:** sin lista pública de bancos aliados ni reservas. Mitigación: cotizar al menos a dos.

**Construir todo nosotros**
- Pros: control total, sin comisión de intermediario, sin dependencia.
- Contras: afiliaciones, certificación, cuentas jurídicas, seguridad y conciliación propias. Meses y mucho más riesgo legal para una empresa de 2 personas. No se justifica con 0 visitas pagadas.

### Recomendación
1. **Ahora:** cobro manual con referencia. Mejorar el flujo de la visita en Odoo (ya tiene el modelo). Regla: confirmar el pago **en la app bancaria**, nunca con captura.
2. **Con 10 visitas pagadas o más de ~20 cobros al mes:** pedir cotización escrita a VEX Pay y a Instapago (o SPIDI). Elegir por costo efectivo, liquidación y condiciones de retención.
3. **Después:** adaptador de webhook en el módulo de Rocca (3–5 días de trabajo, estimado). Lo genérico se puede llevar al repo de la plataforma sendo para otros clientes.
4. **No ahora:** cobro directo con banco.

---

## 5. Decisiones que necesito de ti
1. ¿Aprobamos cuenta AWS **independiente** a nombre de Rocca (no Organizations)?
2. ¿Migramos Odoo en la semana 2–3 de enero, después de la primera semana de ventas? (Recomiendo no migrar durante el lanzamiento.)
3. ¿Empezamos ya el trámite de Meta con Rocca (verificación del negocio y página de privacidad)?
4. ¿Priorizamos comentarios de Instagram antes que WhatsApp?
5. ¿Cobro manual en enero y agregador después de 10 visitas?
6. ¿Pedimos cotización por escrito a VEX Pay y a Instapago (o SPIDI)?

## 6. Qué no verifiqué
- Estado real de la cuenta AWS y de la zona de `roccaingenieria.com` (SSO expirado).
- Tarifa de WhatsApp para Venezuela (la tabla de Meta es extensa; no la leí completa).
- Si AWS acepta tarjetas venezolanas hoy (solo hay testimonio en un foro).
- Cobertura real de Stripe para Venezuela (solo directorio de terceros).
- Tarifas de Instapago, Mega Soft, SPIDI y Ubii (no publicadas).

## Fuentes
- [S1] Instagram private replies: https://developers.facebook.com/documentation/instagram-platform/private-replies
- [S6] VEX Pay precios: https://vexpay.app/precios
- [S7] Tecnolink, guía C2P: https://tecnolink.net/blog/apis-de-pago-movil-c2p-guia-de-integracion-en-venezuela
- [S9] VEX Pay términos (Chu Capital, C.A.): https://docs.vexpay.app/terms
- [S13] Stripe en Venezuela (directorio de terceros): https://www.theinternets.money/providers/stripe/in/venezuela
- [S16] Comparativa de pasarelas (de VEX Pay, sesgada): https://vexpay.app/mejores/pasarelas-de-pago-venezuela
- [S22] Pago móvil, techos del BCV: https://finanzasve.com/pago-movil/
- [S24] Foro: tarjetas venezolanas y AWS: https://platzi.com/discusiones/1323-aws-cloud/45206-que-tarjetas-acepta-aws-para-la-suscripcion-gratuita-las-de-venezuela-estan-bloqueadas-probe-con-payoneer-pero-tampoco-alguna-idea/
- [S27] AWS, métodos de pago aceptados: https://repost.aws/es/knowledge-center/accepted-payment-methods
- [S29] Odoo 20, proveedores de pago: https://www.odoo.com/documentation/20.0/applications/finance/payment_providers.html
- [S35] Precios de WhatsApp Business Platform: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- [S39] Límites de mensajería de WhatsApp: https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits
