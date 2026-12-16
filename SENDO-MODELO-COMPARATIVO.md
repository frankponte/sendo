# sendo · Modelo de negocio: comparativo y recomendación

Fecha: lunes 14 dic 2026. Investigación externa + lo que ya tenemos en el repo. Lo no verificado está marcado.

---

## 1. Tu propuesta, en una frase

sendo implementa, opera y factura todo: el software (Odoo Community), la infraestructura (AWS), el agente de IA y una cuota de desarrollo. El cliente no maneja nada técnico. Al terminar, se le entrega su dominio y un snapshot completo.

Eso es un **proveedor de servicios gestionados (MSP) con facturación de pass-through**. Es un modelo real, y es el que siguen los proveedores de hosting de Odoo que hemos revisado.

## 2. Modelos que existen en el mercado

| Modelo | Cómo cobra | Ejemplo | Pro | Contra |
|---|---|---|---|---|
| **Proyecto + soporte** (lo que hace casi todo partner de Odoo en Venezuela) | Implementación única + horas de soporte | Lixie (Gold Partner Odoo en Venezuela) [S84]; SolveIT, que publica rangos de precio [S79] | Cobras al inicio | "Revenue treadmill": en enero el ingreso vuelve a cero [S70] |
| **Hosting gestionado con marca propia** | Cuota mensual por instancia | DeployMonkey: $99–299/mes por cliente, con el servidor a nombre del cliente o de la agencia [S69] | Ingreso recurrente | Tú guardas la operación y la responsabilidad |
| **Hosting gestionado (SaaS multi-tenant)** | Cuota mensual por plan | Pragmatic Techsoft: kit para partners con facturación automática [S70] | Escala sin más personal | Requiere arquitectura multi-tenant; Rocca tiene Odoo a medida |
| **Reventa de AWS con facturación del partner** | Tú facturas AWS + tu fee; el cliente conserva su cuenta | AWS Billing Transfer para partners del programa Solution Provider [S65][S66] | El cliente es dueño de su organización y puede salir cuando quiera | Requiere entrar al programa; costos y requisitos no verificados aquí |
| **Reventa de licencias Odoo Enterprise** | Comisión de Odoo + servicios | Programa de partners de Odoo: anualidad de US$990 (Learning) o US$3.950 (Ready, Silver, Gold) [S72] | Comisión sobre licencias | Innecesario: Community es gratis, y ya lo decidimos |

## 3. Dónde encaja sendo

**Tu propuesta es el modelo de hosting gestionado con facturación de pass-through.** El ejemplo más parecido es DeployMonkey: el servidor va a nombre del cliente, la agencia lo opera y cobra mensualidad [S69]. Eso resuelve el problema de continuidad y salida que discutimos.

Hay tres diferencias con tu propuesta actual:

1. **Dónde vive la cuenta de AWS.** Hoy Rocca está dentro de tu organización. Con **Billing Transfer**, el cliente puede tener su propia organización de AWS, y tú la facturas como partner [S65]. Ganas el control de facturación sin ser dueño de la cuenta. Eso coincide con la salida limpia y con la continuidad del sitio si sendo deja de operar.
2. **Cómo se cobra.** Separa tres cosas: implementación (alcance fijo por fase, por escrito), cuota mensual (operación, respaldos, soporte, cuota de IA incluida) y costos de nube y de IA trasladados con margen.
3. **Odoo Community, sin programa de partners de Odoo.** No necesitas la anualidad de US$990 o más, porque no revendes licencias [S72].

## 4. Números de referencia (Venezuela y LatAm)

- Implementación de Odoo en una pyme venezolana: US$1.500–12.000 según alcance, con costos ocultos de migración y capacitación [S79]. Es una fuente de un proveedor local, no un estudio de mercado.
- Soporte posterior: US$100–300/mes [S79].
- Odoo Enterprise: US$24,90–37,40 por usuario/mes [S79]. No aplica si nos quedamos en Community.
- Cuotas de referencia de hosting gestionado: US$99–299/mes por cliente [S69].
- Nuestras hipótesis en `docs/business-model.md`: US$79 / 149 / 299 por mes, más implementación de US$500–1.500. Están bien posicionadas dentro de ese rango, pero el soporte sigue siendo el costo que más pesa.

## 5. Riesgos del modelo

- **Horas de soporte.** El modelo solo se sostiene si el soporte es mínimo. Hay que medir horas por cliente desde el primero.
- **Dependencia de ti.** Un solo operador concentra toda la operación. Eso es riesgo para los clientes y para ti.
- **Responsabilidad por datos.** Si sendo guarda cuentas o datos, tiene obligaciones de tratamiento. Con Billing Transfer y cuentas del cliente, la exposición baja.
- **Programa de AWS.** Hay que confirmar si sendo califica, qué cuesta y si funciona con tarjetas y pagos venezolanos. No lo verifiqué.

## 6. Recomendación

1. **Mantén el modelo**: implementación + cuota mensual + nube e IA con margen. Es el que tiene recurrencia y tiene precedentes.
2. **Cambia dónde vive la cuenta de AWS**: cada cliente con su propia organización, facturada por sendo con Billing Transfer. Empieza esto con Rocca, porque ya tiene cuenta.
3. **Mientras se aprueba el programa de partners de AWS**, factura la nube como pass-through en tu propia cuenta, con el detalle de cada cargo.
4. **Pon en el contrato** la salida: dominio a nombre del cliente, snapshot restaurable y plazo de entrega. Ya lo tenemos documentado en `docs/tenant-exit.md`, pero hay que actualizarlo.
5. **Mide horas por cliente** desde el primer mes. Si el soporte crece más que la cuota, el modelo no escala.

## 7. Decisiones

1. ¿Rocca se queda en tu organización o pasa a su propia organización facturada con Billing Transfer?
2. ¿Aplicamos al programa Solution Provider de AWS? Eso requiere revisar costos y requisitos en Partner Central.
3. ¿Cuál es la cuota mensual de Rocca y qué incluye?

## Fuentes
- [S65] AWS, Billing Transfer para partners: https://aws.amazon.com/about-aws/whats-new/2025/11/aws-channel-partner-billing-transfer/
- [S66] AWS Solution Provider Program: https://aws.amazon.com/partners/programs/solution-provider/
- [S69] DeployMonkey, hosting whitelabel de Odoo: https://deploymonkey.com/blog/odoo-whitelabel-hosting
- [S70] Pragmatic Techsoft, de proyectos a MRR: https://blog.pragtech.co.in/how-odoo-partners-can-move-from-one-time-projects-to-monthly-recurring-revenue/
- [S72] Flectic, reseller vs partner de implementación de Odoo: https://flectic.com/blog/odoo-reseller-vs-implementation-partner
- [S79] SolveIT Venezuela, costos de Odoo: https://solveitvzla.com/blog/cuanto-cuesta-implementar-odoo-venezuela-2026.html
- [S84] Lixie Studio, Odoo Gold Partner en Venezuela: https://www.lixie.io/blog/el-blog-de-lixie-1/lixie-studio-se-convierte-en-odoo-gold-partner-en-venezuela-38
