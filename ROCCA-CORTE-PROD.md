# Rocca · Migración de producción a la cuenta de Rocca

Fecha de preparación: lunes 14 dic 2026. Objetivo: que toda la infraestructura de Rocca viva en la cuenta `053454898095`.

## 1. Hecho

| Pieza | Estado |
|---|---|
| Bucket de estado de Terraform en la cuenta de Rocca (`sendo-tfstate-rocca-053454898095`, versionado, cifrado) | Listo |
| Secretos de Odoo copiados a SSM de Rocca (`/rocca-prod/odoo/*`; valores no mostrados) | Listo |
| Red, grupo de seguridad y rol de instancia en la cuenta de Rocca (`infra/envs/rocca-prod`, commit `a92d4f8`) | Aplicado: 6 recursos |
| Snapshot previo al corte `snap-0272dbbb…` (cifrado en la cuenta de sendo) | Completado |
| Copia cifrada para Rocca `snap-00497f12…` y copia local `snap-011cb6b5…` | Completadas |
| Restauración de prueba: AMI `ami-09c0e7c6…`, Odoo 200, 9 leads, neutralizada, sin salida a internet | Verificado |
| CI solo por Tailscale (`http://rocca-ci:8069`) | Hecho |

## 2. Falta antes del corte

1. **Dónde vive la zona `roccaingenieria.com`.** Hoy está en Route 53 de tu cuenta. Opciones:
   - **A. Mantener la zona en tu cuenta** para el corte. Rocca sigue siendo la dueña del dominio, y tú administras el DNS. No requiere tocar el registrador.
   - **B. Mover la zona a la cuenta de Rocca.** Requiere cambiar los nameservers en el registrador. Necesito saber quién registró el dominio y tener acceso.
   - Recomiendo **A para el corte** y **B después**.
2. **Registrador del dominio.** No está en Route 53 Domains de tu cuenta. El correo de Rocca tiene registros de GoDaddy, así que probablemente está ahí.
3. **CloudFront y certificado del portal en la cuenta de Rocca.** Se crean con Terraform. Los registros DNS de validación se escriben en la zona de tu cuenta, con un proveedor alternativo.
4. **Respaldos automáticos en la cuenta de Rocca.** Snapshots diarios del volumen de producción con retención de 30 días (ticket #30). Hoy no existen.
5. **Ventana del corte.** Propuesta: sábado 9 de enero, con aviso a Rocca un día antes.

## 3. Runbook del corte (sábado)

**T-1 día**
- Bajar el TTL del registro de `portal.roccaingenieria.com` a 60 segundos.
- Crear CloudFront y certificado del portal en la cuenta de Rocca.
- Crear un snapshot del día y la AMI nueva.
- Probar la instancia nueva en red privada con `curl --resolve`.

**T0 · congelar**
- `docker stop rocca-poc-odoo-1` en la instancia vieja. Desde aquí no hay escrituras.
- Snapshot final del volumen viejo, copiar a la cuenta de Rocca y registrar la AMI.
- Lanzar la instancia `rocca-prod` desde la AMI, en el grupo de seguridad y con el rol de Rocca.
- Asociar la IP elástica y apuntar el origen del CloudFront nuevo a esa IP.

**T1 · verificar antes del DNS**
- `curl --resolve portal.roccaingenieria.com:443:<IP del CloudFront nuevo>`.
- Login de administrador, conteo de leads igual al origen, Odoo 200.
- No enviar ningún correo ni mensaje de prueba a clientes.

**T2 · cambiar DNS**
- Apuntar el registro `portal` al CloudFront nuevo.
- Revisar desde afuera. Dejar la instancia vieja apagada, no borrada.

**Revertir**
- Antes de T2: `docker start rocca-poc-odoo-1` y no pasa nada.
- Después de T2: volver el registro al CloudFront viejo. Los leads creados en la instancia nueva hay que reconciliarlos a mano.

## 4. Después del corte
- Recrear CI en la cuenta de Rocca. No necesita datos: es desechable.
- Mover el sitio React (`fe-rocca`: S3, CloudFront y WAF) a la cuenta de Rocca.
- Mover la zona DNS cuando haya acceso al registrador.
- Borrar las copias de la cuenta de sendo a los 30 días.
- Actualizar `docs/tenant-exit.md`, `docs/proposals/rocca.md` y el tablero de tickets.

## 5. Riesgos
- **Datos reales.** Ya hay leads del formulario. El acuerdo de datos (ticket #22) sigue sin firmar.
- **Rollback después de T2.** Los leads que entren en la instancia nueva no vuelven a la vieja.
- **Terraform tiene dos cuentas.** El entorno `rocca-prod` apunta a Rocca. Los registros de DNS se crean con un proveedor que apunta a tu cuenta, hasta que se mueva la zona.
