# Handoff: Rocca (web, funnel, Odoo CI)

Fecha de corte: 12 dic 2026. Dueño: Frank. Idioma de trabajo: español (el usuario escribe a veces en inglés).

## Regla general
- **Ambiente de prueba por defecto: ci.** React → `ci.roccaingenieria.com` (`npm run deploy:ci` + `smoke:ci`). Odoo → `portal.ci.roccaingenieria.com`.
- **No llamadas telefónicas, en ningún canal.** Se quitó "devolución de llamada" del embudo, contacto y FAQ.
- **No cobrar en el formulario.** Flujo: lead (sin cobro) → confirmar visita pagando y elegir horario → correo de confirmación → lead ganado → visita.
- Ambiente de prod (`roccaingenieria.com`, `portal.roccaingenieria.com`) **no** se toca sin pedirlo.

## Repos, ramas y worktrees
| Worktree | Rama | Estado |
|---|---|---|
| `sendo/fe-rocca` | `feat/rocca-motion` | Ya mergeada a `main` (PR #9). Tiene `infra/envs/ci/backend.hcl` y `.terraform.lock.hcl` sin trackear: **no commitear**. Stash `stash@{0}` con WIP de fuentes Archivo/DM Sans (superado por motion). |
| `sendo/fe-rocca-main` | `feat/funnel-mobile` | **Trabajo activo.** HEAD `96f7074`, PR #10 abierto (no mergeado). Contiene: `/instagram`, sin llamadas, vidrio del embudo, formulario por pasos. Tiene `backend.hcl` sin trackear (no commitear). |
| `sendo/fe-rocca-odoo` | `feat/odoo-webbuilder` | HEAD `6e0283e`, pusheado. Traductor React→Odoo (`npm run odoo:build`) y módulo `odoo/rocca_website`. **Falta re-generar** con los cambios de funnel/formulario (ver pendientes). |
| `sendo/sendo-init-rocca-poc` | `feat/rocca-poc` | Commit `f19f759` (entorno `infra/envs/rocca-ci`) ya en origen. Otra sesión también trabaja en este repo. |

`fe-rocca-inbox-agent` pertenece a otra sesión (rama `feat/inbox-agent-flow`). No tocar.

## Qué está desplegado en ci (React)
- Deploy desde `feat/funnel-mobile` (rama **no** mergeada). Bucket `rocca-web-ci-961341521204`, CloudFront `d2oiuvm2dhpy3t.cloudfront.net`.
- `/instagram` (embudo, vidrio líquido, sin video) y `/#instagram` → redirige a `/instagram`.
- Cotización por pasos en `#cotizar` (servicio → dirección/ciudad/referencia → contacto). Paso 1 verificado en navegador.
- **Lead endpoint**: `lib/lead.ts` toma `VITE_LEAD_ENDPOINT` en build o `CONFIG.leadEndpoint` (vacío en `main`). Sin endpoint, el formulario muestra "No pudimos enviar…" (honesto). Para probar leads hay que construir con `VITE_LEAD_ENDPOINT` (ver PR #8 y ticket #51).

## Qué está en Odoo CI (`portal.ci.roccaingenieria.com`)
- Infra: EC2 `i-076abf5bc68c7dc92` (t4g.small, EIP 100.60.109.34), CloudFront `E13D6FLH7BB3B1`, contenedores `rocca-ci-odoo-1` y `rocca-ci-postgres-1`. Secretos SSM `/rocca-ci/*`. Bucket de tránsito `sendo-rocca-ci-artifacts-961341521204` (expira a 7 días, carpeta `module/`).
- Base `rocca_ci` = copia del respaldo de prod de 2026-12-12 03:15 UTC, **neutralizada** (`odoo neutralize`; la cinta "NEUTRALIZED" es normal).
- Usuarios: solo `admin` (contraseña en SSM `/rocca-ci/odoo/admin_login_password`), `__system__`, `public`, `portaltemplate`. Los usuarios copiados de prod **se borraron** (ticket #64 para crear los reales desde cero).
- Idioma: solo `es_VE` activo (en_US desactivado); website, admin y usuario público en es_VE.
- Tema `theme_sendo` = commit `09b9c56` de prod (verificado por md5). El repo está más adelante (ticket #68, decidir).
- `rocca_website` instalado. La landing vive en **`/rocca-test`**: `theme_sendo` sobreescribe `/` y redirige a login (ticket #63). `homepage_url` vacío.
- CSS de Rocca solo en su página (bundle `rocca_website.assets_home`, slot `head`). El `img{display:block}` global ya no contamina el login.
- `noindex` pendiente en Odoo CI.

## Cómo operar (lo que costó aprender)
- **OpenTofu sí funciona** en este PC: `…/WinGet/Packages/OpenTofu.Tofu_Microsoft.Winget.Source_8wekyb3d8bbwe/tofu.exe`. Usar `AWS_PROFILE=sendo`. Siempre `plan -out` y borrar el archivo de plan después (tiene secretos).
- AWS CLI: `/c/Program Files/Amazon/AWSCLIV2/aws`. Para SSM: `MSYS_NO_PATHCONV=1`.
- **Comandos en la instancia de ci**: mandar el script en base64 (`echo <b64> | base64 -d > /tmp/x.sh`). Las comillas anidadas por SSM fallan con frecuencia. Sin `set -x` si hay secretos.
- Addons de Odoo CI: `/var/lib/docker/volumes/rocca-ci_odoo-data/_data/.local/share/Odoo/addons/20.0/` (NO `/var/lib/odoo/addons`; ese no está en `addons_path`). Dueño = uid de `/var/lib/odoo`.
- Actualizar un módulo: `docker exec rocca-ci-odoo-1 odoo -d rocca_ci -u <modulo> --stop-after-init --no-http`, luego `docker restart`.
- Registros `noupdate="1"` (la página de `rocca_website`) **no se actualizan con `-u`**: parchear el `arch_db` con el ORM (`with_context(lang='en_US')`).
- Odoo 20: `ir.config_parameter.set_param` no existe; usar `search`/`create`. `website.page.url` es JSON traducible.
- Git Bash: `curl -o ~/x` y `grep ~/x` pueden apuntar a rutas distintas; usar stdout o `/tmp`.
- obscura `eval`: las funciones `async` devuelven `{}`. Usar código síncrono.
- No se puede emular viewport móvil con obscura: el comportamiento móvil se verificó en código, no en un teléfono real.

## Pendientes, por prioridad
1. **Decisión de producto — etapa 2 del flujo** (confirmar visita pagando y elegir horario). Faltan: proveedor de pago y moneda, monto de la visita, fuente de horarios (calendario de Odoo o externo).
2. **Etapa 3**: correo de confirmación (proveedor, ver skill `client-email-odoo`) y marcar lead como ganado en Odoo CRM.
3. **Destino de leads**: decidir `VITE_LEAD_ENDPOINT` de ci y prod (#51, #57). Sin esto el formulario no llega a Odoo.
4. **Traducir a Odoo** el embudo y el formulario nuevo (`npm run odoo:build` en `fe-rocca-odoo` **después** de mergear `feat/funnel-mobile` o cherry-pick). Pendiente en #66.
5. **Decidir la raíz `/` del portal** (#63): theme_sendo redirige a login.
6. **Decidir la versión del tema** (#68): repo vs prod.
7. **Usuarios reales desde cero** en ci y luego prod (#64). Datos copiados de prod en ci (#65): política de purga antes de cualquier uso con clientes.
8. **Revisión en teléfono real** del embudo (`/instagram`) y del paso del formulario. Si el vidrio (blur) va lento en móvil, quitarlo solo en móvil (pendiente de confirmar con Frank).
9. **Ci**: `noindex` en Odoo CI; apagar la instancia cuando no se use (la IP elástica se conserva).
10. **Stash de fuentes** en `fe-rocca` (#67): decidir y limpiar.

## Tickets y PRs
- Tablero: `frankponte/sendo-init`, proyecto #2. Abiertos relevantes: #51 (leads), #57 (leads prod), #62 (ci), #63 (raíz `/`), #64 (usuarios), #65 (datos de prod), #66 (`rocca_website`), #67 (stash), #68 (versión de tema).
- Repo de la landing: `frankponte/fe-rocca`. PR #9 mergeado (motion a main, `aeb8b39`). PR #10 abierto (`feat/funnel-mobile`, `96f7074`).

## Decisiones tomadas (no re-preguntar)
- Dirección del proyecto: campos normales, no Google Maps (cobra por API). Mapa con pin (OpenStreetMap, sin llave) queda para la etapa de agendar la visita, si se pide.
- Dirección y ciudad obligatorias en cotización; referencia opcional.
- Vidrio líquido del embudo: el usuario lo quiere (ver `src/styles/funnel-glass.css`).
- Servicios del formulario: los 4 de `SERVICES` + "No estoy seguro".
