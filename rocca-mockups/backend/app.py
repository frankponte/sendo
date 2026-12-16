"""Backend de PRUEBA de la pagina de pago de Rocca (solo CI, sandbox).

- Cada cobro sale de CATALOG (en produccion: Odoo). El navegador manda codigo del cobro, nunca el monto.
- Compuerta: ninguna sesion de pago se crea sin una visita con datos basicos del mismo cobro.
- Claves desde SSM al arrancar. VEX: solo sesiones de prueba (livemode=false).
- Referencia ROCCA-NNNN solo despues de un pago confirmado.
"""
import base64
import json
import os
import re
import threading
import urllib.error
import urllib.request
import hmac
import smtplib
from email.message import EmailMessage
import uuid
from datetime import date, datetime, timedelta, timezone
from datetime import time as dtime
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

VEX_BASE = "https://api.vexpay.app"
PP_BASE = "https://api-m.sandbox.paypal.com"
ORIGIN = "https://ci.roccaingenieria.com"
STATE = "/opt/pay-test/state.json"
TZ = timezone(timedelta(hours=-4))  # Caracas (sin horario de verano)
VISIT_MIN = 60
LEAD_HOURS = 24
HORIZON_DAYS = 92
SLOT_FMT = "%Y-%m-%dT%H:%M:%S"
AVAIL_PREFIX = "disponible"  # eventos de Odoo que empiezan con esto = horario disponible
ODOO_URL = os.environ.get("ODOO_URL", "http://127.0.0.1:8069")
ODOO_DB = os.environ.get("ODOO_DB", "rocca_ci")
ODOO_LOGIN = os.environ.get("ODOO_LOGIN", "")
ODOO_KEY = os.environ.get("ODOO_KEY", "")
_odoo_uid = None


LOCK = threading.Lock()
SITE = "https://roccaingenieria.com/"


def done_page(msg):
    html = ("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            "<body style='font-family:sans-serif;text-align:center;padding:64px 20px;color:#172234'>"
            "<h2 style='margin:0 0 18px'>%s</h2>"
            "<p style='color:#5b6b82'>Puedes guardar tu comprobante antes de salir.</p>"
            "<p><a href='%s' style='display:inline-block;margin-top:12px;padding:14px 26px;border:1.5px solid #172234;border-radius:14px;color:#172234;text-decoration:none;font-weight:700'>Ir a Rocca</a></p></body>") % (msg, SITE)
    return html.encode()

VEX_KEY = os.environ.get("VEX_KEY", "")
PP_ID = os.environ.get("PP_ID", "")
PP_SECRET = os.environ.get("PP_SECRET", "")

# Metodos que la pagina puede pedir a VEX (la eleccion se hace aqui, no dentro de VEX)
VEX_METHODS = {"pago_movil", "vpos"}

GENERIC_ERROR = "Ha ocurrido un error. Intenta nuevamente más tarde."
SMTP_HOST = os.environ.get("SMTP_HOST", "")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "465") or 465)
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
MAIL_CI = os.environ.get("ROCCA_ENV", "") == "ci"  # en CI solo se envia a @roccaingenieria.com y con [CI]


def notify_paid(st, pay):
    """Correo de confirmacion al cliente (una sola vez por pago)."""
    if pay.get("emailed") or not SMTP_HOST:
        return
    v = st["visits"].get(pay.get("visitId") or "", {})
    to = (v.get("email") or "").strip()
    if not to or (MAIL_CI and not to.lower().endswith("@roccaingenieria.com")):
        return
    msg = EmailMessage()
    msg["Subject"] = ("[CI] " if MAIL_CI else "") + "Pago recibido · " + str(pay.get("reference", ""))
    msg["From"] = SMTP_USER
    msg["To"] = to
    msg.set_content(
        "Hola " + str(v.get("name", "")).split(" ")[0] + ",\n\n"
        "Recibimos tu pago de US$ " + str(pay.get("amountUsd", "")) + " por la visita técnica.\n"
        "Referencia: " + str(pay.get("reference", "")) + "\n\n"
        "Te escribiremos para agendar el día de la visita.\n\nRocca Ingeniería")
    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20) as s:
            s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
        pay["emailed"] = True
    except Exception:
        pass  # el pago ya quedo registrado; el correo se reintenta en la siguiente consulta


VEX_ERRORS = {
    "G51": "Tu tarjeta no tiene fondos suficientes. Prueba con otra tarjeta o paga con pago móvil.",
    "G55": "El PIN de tu tarjeta es incorrecto. Revísalo e intenta de nuevo.",
    "G38": "Tu tarjeta está bloqueada por demasiados intentos de PIN. Comunícate con tu banco.",
    "G54": "Tu tarjeta está vencida. Prueba con otra tarjeta.",
    "G36": "Tu tarjeta no permite este tipo de pago. Prueba con otra tarjeta o con pago móvil.",
    "G58": "Tu tarjeta no permite este tipo de pago. Prueba con otra tarjeta o con pago móvil.",
    "G41": "Tu banco no autorizó esta operación. Comunícate con tu banco.",
    "G43": "Tu banco no autorizó esta operación. Comunícate con tu banco.",
    "G59": "Tu banco no autorizó esta operación. Comunícate con tu banco.",
    "G02": "Tu banco necesita confirmar esta operación. Comunícate con tu banco.",
    "G96": "Tu banco no respondió. Intenta de nuevo en unos minutos.",
    "G68": "Tu banco no respondió. Intenta de nuevo en unos minutos.",
}
PAYPAL_ERRORS = {
    "INSTRUMENT_DECLINED": "Tu tarjeta fue rechazada. Prueba con otra o paga con tu cuenta PayPal.",
}

# Catalogo de cobros (PRUEBA). Lo que pide cada cobro antes de pagar: service | identity | contact
CATALOG = {
    "visita": {
        "kind": "visit",
        "title": "Visita técnica de evaluación",
        "subtitle": "Un ingeniero de Rocca visita tu terreno o proyecto y define el alcance.",
        "lines": [("Visita técnica de evaluación", "30.00")],
        "schedule": True,
        "requires": ["name", "contact"],
    },
    "anticipo-demo": {
        "kind": "project",
        "title": "Anticipo de obra (prueba)",
        "subtitle": "Pago de prueba para validar el flujo de proyectos. No corresponde a una obra real.",
        "lines": [("Anticipo 30 % · etapa de cimentación", "4500.00")],
        "schedule": False,
        "requires": ["name", "contact"],
    },
}

# Leads de prueba (en produccion vienen de Odoo, por el token del enlace)
DEMO_LEADS = {
    "demo-ig": {"source": "instagram", "service": "Remodelar", "name": "Ana", "phone": "", "email": ""},
    "demo-wa": {"source": "whatsapp", "service": "Construir", "name": "Carlos Gómez", "phone": "+58 414 000 0000", "email": ""},
    "demo-web": {"source": "web", "service": "Diseñar", "name": "María Pérez", "rif": "V-12345678", "type": "natural",
                 "phone": "+58 412 000 0000", "email": "maria@correo.com", "city": "Chacao, Miranda",
                 "address": "Av. Principal, edif. 1, piso 2"},
}


def charge(code):
    c = CATALOG.get(code or "visita")
    if not c:
        return None
    total = sum(Decimal(v) for _, v in c["lines"])
    return {"code": code or "visita", "kind": c["kind"], "title": c["title"], "subtitle": c["subtitle"],
            "lines": [{"label": l, "usd": v} for l, v in c["lines"]], "totalUsd": "%.2f" % total,
            "schedule": c["schedule"], "requires": c["requires"]}


def load_state():
    if not os.path.exists(STATE):
        return {"counter": 0, "visits": {}, "payments": {}}
    with open(STATE) as f:
        return json.load(f)


def save_state(s):
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(s, f, indent=2)
    os.replace(tmp, STATE)


def http(method, url, headers=None, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw or b"{}")
        except ValueError:
            return e.code, {"raw": raw.decode(errors="replace")[:300]}


def pp_token():
    basic = base64.b64encode(("%s:%s" % (PP_ID, PP_SECRET)).encode()).decode()
    req = urllib.request.Request(PP_BASE + "/v1/oauth2/token", method="POST",
                                 data=b"grant_type=client_credentials",
                                 headers={"Authorization": "Basic " + basic,
                                          "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["access_token"]


def pp_finish(oid):
    """Si la orden fue aprobada en PayPal, la captura y marca el pago. Devuelve (reference|None, status)."""
    tok = pp_token()
    code, o = http("GET", PP_BASE + "/v2/checkout/orders/%s" % oid, {"Authorization": "Bearer " + tok})
    if code != 200:
        return None, "lookup"
    if o.get("status") == "APPROVED":
        code, c = http("POST", PP_BASE + "/v2/checkout/orders/%s/capture" % oid,
                       {"Authorization": "Bearer " + tok, "Content-Type": "application/json",
                        "PayPal-Request-Id": str(uuid.uuid4())}, {})
        o = c if code in (200, 201) else {"status": "capture_failed"}
    if o.get("status") != "COMPLETED":
        return None, o.get("status")
    with LOCK:
        st = load_state()
        pay = st["payments"].get(oid, {"provider": "paypal"})
        if pay.get("status") != "paid":
            pay["status"] = "paid"
            pay["reference"] = next_reference(st)
            notify_paid(st, pay)
            st["payments"][oid] = pay
            save_state(st)
        return pay["reference"], "COMPLETED"


def next_reference(state):
    state["counter"] += 1
    return "ROCCA-%04d" % state["counter"]


def vex_headers(idem=None):
    h = {"content-type": "application/json", "x-api-key": VEX_KEY}
    if idem:
        h["Idempotency-Key"] = idem
    return h


def basics_missing(v, requires):
    """Lista de datos basicos que faltan para cobrar. Vacia = se puede pagar."""
    miss = []
    if "service" in requires and not v.get("service"):
        miss.append("service")
    if "name" in requires and len((v.get("name") or "").split()) < 2:
        miss.append("name")
    if "identity" in requires:
        if len((v.get("name") or "").split()) < 2:
            miss.append("name")
        if not v.get("rif"):
            miss.append("rif")
    if "contact" in requires and not (v.get("phone") or v.get("email")):
        miss.append("contact")
    return miss


def validate_visit(body, requires):
    bad, fields = [], {}
    def s(k, n):
        return str(body.get(k, "")).strip()[:n]
    fields["service"] = s("service", 80)  # viene del lead; no se pregunta
    if "service" in requires:
        fields["service"] = s("service", 80)
        if not fields["service"]:
            bad.append("service")
    if "name" in requires:
        fields["name"] = s("name", 120)
        if len(fields["name"].split()) < 2:
            bad.append("name")
    if "identity" in requires:
        fields["type"] = s("type", 12)
        fields["name"] = s("name", 120)
        rif = s("rif", 30).upper().replace(" ", "")
        fields["company"] = s("company", 160) if fields["type"] == "juridica" else ""
        if len(fields["name"].split()) < 2:
            bad.append("name")
        if fields["type"] == "juridica":
            ok = re.match(r"^[JGVE]-?\d{8}-?\d$", rif)  # razon social es opcional
        else:
            ok = re.match(r"^(V|E)-?\d{6,9}$", rif) or re.match(r"^P-?[A-Z0-9]{6,12}$", rif)
        if not ok:
            bad.append("rif")
        fields["rif"] = rif
    if "contact" in requires:
        fields["phone"] = s("phone", 40)
        fields["email"] = s("email", 120)
        if not (7 <= len(re.sub(r"\D", "", fields["phone"])) <= 15 and re.match(r"^\+?[0-9 \-()]+$", fields["phone"].strip())):
            bad.append("phone")
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$", fields["email"]):
            bad.append("email")
    if body.get("consent") is not True:
        bad.append("consent")
    return fields, bad





def odoo_rpc(service, method, args):
    body = json.dumps({"jsonrpc": "2.0", "method": "call", "params": {"service": service, "method": method, "args": args}, "id": 1}).encode()
    req = urllib.request.Request(ODOO_URL + "/jsonrpc", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        out = json.loads(r.read())
    if out.get("error"):
        raise RuntimeError("odoo")
    return out["result"]


def odoo(model, method, args, kwargs=None):
    global _odoo_uid
    if _odoo_uid is None:
        _odoo_uid = odoo_rpc("common", "authenticate", [ODOO_DB, ODOO_LOGIN, ODOO_KEY, {}])
        if not _odoo_uid:
            raise RuntimeError("odoo_auth")
    return odoo_rpc("object", "execute_kw", [ODOO_DB, _odoo_uid, ODOO_KEY, model, method, args, kwargs or {}])


def to_utc_str(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def from_utc_str(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(TZ)


def expand_events(lo, hi):
    """Eventos reales de Odoo que tocan [lo, hi) (hora de Caracas). Odoo guarda cada ocurrencia recurrente como evento propio."""
    dom = ["&", ("active", "=", True), ("stop", ">=", to_utc_str(lo)), ("start", "<=", to_utc_str(hi))]
    evs = odoo("calendar.event", "search_read", [dom], {"fields": ["name", "start", "stop"]})
    out = []
    for e in evs:
        s, f = from_utc_str(e["start"]), from_utc_str(e["stop"])
        if s < hi and f > lo:
            out.append((e["name"], s, f))
    return out


def is_avail(name):
    return (name or "").strip().lower().startswith(AVAIL_PREFIX)


def day_slots(d_from, d_to):
    lo = datetime.combine(d_from, dtime(0), tzinfo=TZ)
    hi = datetime.combine(d_to + timedelta(days=1), dtime(0), tzinfo=TZ)
    now = datetime.now(TZ) + timedelta(hours=LEAD_HOURS)
    evs = expand_events(lo, hi)
    avail = [(s, f) for n, s, f in evs if is_avail(n)]
    busy = [(s, f) for n, s, f in evs if not is_avail(n)]
    seen, out = set(), []
    for a_s, a_f in avail:
        t = a_s
        while t + timedelta(minutes=VISIT_MIN) <= a_f:
            e = t + timedelta(minutes=VISIT_MIN)
            key = t.strftime(SLOT_FMT)
            if t >= now and lo <= t < hi and key not in seen:
                seen.add(key)
                taken = any(bs < e and bf > t for bs, bf in busy)
                out.append({"start": key, "end": e.strftime(SLOT_FMT), "status": "taken" if taken else "free"})
            t = e
    out.sort(key=lambda x: x["start"])
    return out


def availability_summary():
    today = datetime.now(TZ).date()
    until = today + timedelta(days=HORIZON_DAYS)
    lo = datetime.combine(today, dtime(0), tzinfo=TZ)
    hi = datetime.combine(until, dtime(0), tzinfo=TZ)
    avail = [(s, f) for n, s, f in expand_events(lo, hi) if is_avail(n)]
    hhmm = lambda m: "%02d:%02d" % (m // 60, m % 60)
    starts = [s.hour * 60 + s.minute for s, _ in avail]
    ends = [f.hour * 60 + f.minute for _, f in avail]
    return {"days": sorted({s.isoweekday() for s, _ in avail}),
            "start": hhmm(min(starts)) if starts else "10:00",
            "end": hhmm(max(ends)) if ends else "16:00",
            "slot": VISIT_MIN, "today": today.isoformat(), "until": until.isoformat()}


def visit_paid(st, vid):
    return any(p.get("visitId") == vid and p.get("status") == "paid" for p in st["payments"].values())


class H(BaseHTTPRequestHandler):
    server_version = "rocca-pay-test"

    def _html(self, raw):
        self.send_response(200)
        self.send_header("content-type", "text/html; charset=utf-8")
        self.send_header("cache-control", "no-store")
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _json(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("cache-control", "no-store")
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _body(self):
        n = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(n) if n else b""
        for enc in ("utf-8", "latin-1"):
            try:
                return json.loads(raw.decode(enc) or "{}")
            except (UnicodeDecodeError, ValueError):
                continue
        return {}

    def _query(self):
        return {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        try:
            return self._get()
        except Exception as e:
            return self._json(500, {"error": "server", "detail": type(e).__name__})

    def do_POST(self):
        try:
            return self._post()
        except Exception as e:
            return self._json(500, {"error": "server", "detail": type(e).__name__})

    def _get(self):
        path = self.path.split("?")[0].rstrip("/")
        q = self._query()
        if path.startswith("/pay/api/paypal/status/"):
            oid = path.rsplit("/", 1)[-1]
            ref, pst = pp_finish(oid)
            return self._json(200, {"paid": ref is not None, "reference": ref, "status": pst})
        if path == "/pay/api/paypal/return":
            oid = q.get("token", "")
            ref, pst = pp_finish(oid) if oid else (None, "missing")
            return self._html(done_page("Pago recibido. Gracias." if ref else "No pudimos confirmar el pago."))
        if path == "/pay/api/return":
            msg = q.get("msg", "")
            text = {"vex": "Pago recibido. Gracias.", "cancel": "Pago cancelado. No se cobró nada."}.get(msg, "Listo.")
            return self._html(done_page(text))
        if path == "/pay/api/availability/config":
            try:
                return self._json(200, availability_summary())
            except (RuntimeError, OSError):
                return self._json(503, {"error": "calendar_unavailable"})
        if path == "/pay/api/availability":
            q = self._query()
            today = datetime.now(TZ).date()
            try:
                lo = max(date.fromisoformat(q.get("from", today.isoformat())), today)
                hi = min(date.fromisoformat(q.get("to", today.isoformat())), today + timedelta(days=HORIZON_DAYS))
            except ValueError:
                return self._json(422, {"error": "validation"})
            try:
                slots = day_slots(lo, hi) if lo <= hi else []
            except (RuntimeError, OSError):
                return self._json(503, {"error": "calendar_unavailable"})
            return self._json(200, {"slots": slots})
        if path == "/pay/api/config":
            status, qt = http("GET", VEX_BASE + "/v1/quote?usdAmount=30", vex_headers())
            bank = (qt.get("sources") or {}).get("bank", {}) if status == 200 else {}
            return self._json(200, {"bcvRate": round(qt.get("bcvRate", 0), 2) if status == 200 else None,
                                    "bcvUpdatedAt": bank.get("fetchedAt") or qt.get("fetchedAt"),
                                    "paypalClientId": PP_ID, "paypalEnv": "sandbox"})
        if path == "/pay/api/resume":
            vid = str(q.get("v", ""))
            with LOCK:
                st = load_state()
                v = st["visits"].get(vid)
                if not v:
                    return self._json(404, {"error": "no_visit"})
                for sid, pay in list(st["payments"].items()):
                    if pay.get("visitId") == vid and pay.get("provider") == "vex" and pay.get("status") != "paid":
                        code_s, s = http("GET", VEX_BASE + "/v1/checkout/sessions/" + sid, vex_headers())
                        if code_s == 200 and s.get("status") == "paid":
                            pay["status"] = "paid"
                            pay["reference"] = next_reference(st)
                            notify_paid(st, pay)
                save_state(st)
            pays = [p for p in st["payments"].values() if p.get("visitId") == vid and p.get("status") == "paid"]
            return self._json(200, {"visitId": vid, "paid": bool(pays), "reference": pays[0].get("reference") if pays else None,
                                    "name": v.get("name", ""), "phone": v.get("phone", ""), "email": v.get("email", ""),
                                    "service": v.get("service", ""), "city": v.get("city", ""), "address": v.get("address", ""),
                                    "rif": v.get("rif", ""), "type": v.get("type", ""), "company": v.get("company", "")})
        if path == "/pay/api/payment":
            p = charge(q.get("p"))
            if not p:
                return self._json(404, {"error": "unknown_payment"})
            status, qt = http("GET", VEX_BASE + "/v1/quote?usdAmount=%s" % p["totalUsd"], vex_headers())
            p["vesAmount"] = qt.get("vesAmount") if status == 200 else None
            return self._json(200, p)
        if path == "/pay/api/prefill":
            lead = DEMO_LEADS.get(q.get("lead", ""), {})
            return self._json(200, {"data": lead})
        if path.startswith("/pay/api/vex/status/"):
            sid = path.rsplit("/", 1)[-1]
            status, s = http("GET", VEX_BASE + "/v1/checkout/sessions/" + sid, vex_headers())
            if status != 200:
                return self._json(502, {"error": "vex_status", "code": status})
            if s.get("livemode") is not False:
                return self._json(403, {"error": "not_test_mode"})
            with LOCK:
                st = load_state()
                pay = st["payments"].get(sid)
                if pay and pay.get("status") != "paid" and s.get("status") == "paid":
                    pay["status"] = "paid"
                    pay["reference"] = next_reference(st)
                    notify_paid(st, pay)
                    save_state(st)
                reference = pay.get("reference") if pay else None
                paid = bool(pay and pay.get("status") == "paid")
            fail = s.get("failureCode") or (s.get("payment") or {}).get("failureCode")
            failed = bool(fail) and not paid
            return self._json(200, {"status": s.get("status"), "paid": paid, "reference": reference,
                                    "failed": failed, "code": fail if failed else None,
                                    "message": (VEX_ERRORS.get(fail, GENERIC_ERROR) if failed else None)})
        self._json(404, {"error": "not_found"})

    def _gate(self, body):
        """Devuelve (payment, visit, error). Sin visita con datos basicos no hay cobro."""
        p = charge(body.get("p"))
        if not p:
            return None, None, (404, {"error": "unknown_payment"})
        with LOCK:
            st = load_state()
        v = st["visits"].get(str(body.get("visitId") or ""))
        if not v or v.get("payment") != p["code"]:
            return None, None, (409, {"error": "no_visit", "message": "Primero confirma tus datos."})
        miss = basics_missing(v, p["requires"])
        if miss:
            return None, None, (409, {"error": "incomplete", "fields": miss})
        return p, v, None

    def _post(self):
        path = self.path.split("?")[0].rstrip("/")
        body = self._body()

        if path == "/pay/api/visit":
            code = str(body.get("p") or "visita")
            c = CATALOG.get(code)
            if not c:
                return self._json(404, {"error": "unknown_payment"})
            fields, bad = validate_visit(body, c["requires"])
            if bad:
                return self._json(422, {"error": "validation", "fields": bad})
            fields.update({"payment": code, "consent": True})
            with LOCK:
                st = load_state()
                vid = str(body.get("visitId") or "")
                if vid in st["visits"] and st["visits"][vid].get("payment") == code:
                    st["visits"][vid].update(fields)   # editar la misma solicitud
                else:
                    vid = str(uuid.uuid4())
                    st["visits"][vid] = fields
                save_state(st)
            return self._json(200, {"visitId": vid})

        if path == "/pay/api/book":
            vid = str(body.get("visitId") or "")
            slot = str(body.get("slot") or "")
            try:
                s_naive = datetime.strptime(slot, SLOT_FMT)
            except ValueError:
                return self._json(422, {"error": "validation", "fields": ["slot"]})
            s_dt = s_naive.replace(tzinfo=TZ)
            try:
                with LOCK:
                    st = load_state()
                    v = st["visits"].get(vid)
                    if not v:
                        return self._json(409, {"error": "no_visit"})
                    if not visit_paid(st, vid):
                        return self._json(402, {"error": "not_paid"})
                    match = [x for x in day_slots(s_dt.date(), s_dt.date()) if x["start"] == slot]
                    if not match:
                        return self._json(422, {"error": "slot_invalid"})
                    if match[0]["status"] != "free":
                        return self._json(409, {"error": "slot_taken"})
                    desc = "\n".join(["Cliente: " + str(v.get("name", "")), "Contacto: " + str(v.get("phone", "")) + " " + str(v.get("email", "")),
                                      "Ciudad: " + str(v.get("city", "")), "Dirección: " + str(v.get("address", "")),
                                      "RIF: " + str(v.get("rif", "")), "Ref. Rocca: " + vid])
                    ev = odoo("calendar.event", "create", [[{"name": "Visita técnica · " + str(v.get("name", "cliente")),
                              "start": to_utc_str(s_dt), "stop": to_utc_str(s_dt + timedelta(minutes=VISIT_MIN)),
                              "allday": False, "description": desc}]])
                    v["slot"] = slot
                    v["odoo_event"] = ev[0] if isinstance(ev, list) else ev
                    save_state(st)
            except (RuntimeError, OSError):
                return self._json(503, {"error": "calendar_unavailable"})
            return self._json(200, {"ok": True, "slot": slot})
        if path == "/pay/api/schedule":
            vid = str(body.get("visitId") or "")
            city = str(body.get("city", "")).strip()[:120]
            address = str(body.get("address", "")).strip()[:200]
            bad = []
            if len(city) < 3: bad.append("city")
            if len(address) < 8: bad.append("address")
            inv = bool(body.get("invoice"))
            rif = str(body.get("rif", "")).strip().upper().replace(" ", "")[:30]
            company = str(body.get("company", "")).strip()[:160]
            if inv and not re.match(r"^([VE]-?\d{6,9}|[JG]-?\d{8}-?\d|P-?[A-Z0-9]{6,12})$", rif):
                bad.append("rif")
            juridica = rif[:1] in ("J", "G")
            if bad:
                return self._json(422, {"error": "validation", "fields": bad})
            with LOCK:
                st = load_state()
                v = st["visits"].get(vid)
                if not v:
                    return self._json(409, {"error": "no_visit"})
                if not visit_paid(st, vid):
                    return self._json(402, {"error": "not_paid"})
                v.update({"city": city, "address": address})
                if inv:
                    v.update({"invoice": True, "rif": rif, "type": "juridica" if juridica else "natural",
                              "company": company if juridica else ""})
                else:
                    v.update({"invoice": False})
                save_state(st)
            return self._json(200, {"ok": True})

        if path == "/pay/api/vex/session":
            p, v, err = self._gate(body)
            if err:
                return self._json(*err)
            methods = [m for m in (body.get("methods") or []) if m in VEX_METHODS]
            idem = str(uuid.uuid4())
            status, s = http("POST", VEX_BASE + "/v1/checkout/sessions", vex_headers(idem),
                             {"amountUsd": float(p["totalUsd"]), "description": p["title"] + " (prueba)",
                              "reference": p["code"] + "-" + idem[:8], "allowedOrigins": [ORIGIN],
                              **({"methods": methods} if methods else {}),
                              "successUrl": ORIGIN + "/pay/?p=" + p["code"] + "&v=" + str(body.get("visitId") or ""), "cancelUrl": ORIGIN + "/pay/?p=" + p["code"] + "&v=" + str(body.get("visitId") or "")})
            if status not in (200, 201):
                return self._json(502, {"error": "vex_session", "code": status, "detail": s.get("message") if isinstance(s, dict) else None})
            if s.get("livemode") is not False:
                return self._json(403, {"error": "not_test_mode"})
            with LOCK:
                st = load_state()
                st["payments"][s["id"]] = {"provider": "vex", "status": "open", "amountUsd": p["totalUsd"], "payment": p["code"], "visitId": body.get("visitId")}
                save_state(st)
            return self._json(200, {"id": s["id"], "clientSecret": s.get("clientSecret"), "url": s.get("url")})

        if path == "/pay/api/paypal/order":
            p, v, err = self._gate(body)
            if err:
                return self._json(*err)
            tok = pp_token()
            status, o = http("POST", PP_BASE + "/v2/checkout/orders",
                             {"Authorization": "Bearer " + tok, "Content-Type": "application/json",
                              "PayPal-Request-Id": str(uuid.uuid4())},
                             {"intent": "CAPTURE", "purchase_units": [{
                                 "description": (p["title"] + " (prueba)")[:127],
                                 "amount": {"currency_code": "USD", "value": p["totalUsd"]}}],
                              "application_context": {
                                  "return_url": ORIGIN + "/pay/api/paypal/return",
                                  "cancel_url": ORIGIN + "/pay/api/return?msg=cancel",
                                  "user_action": "PAY_NOW", "landing_page": "BILLING" if body.get("mode") == "card" else "NO_PREFERENCE",
                                  "shipping_preference": "NO_SHIPPING"}})
            if status not in (200, 201):
                return self._json(502, {"error": "paypal_order", "code": status})
            approve = next((l["href"] for l in o.get("links", []) if l.get("rel") in ("payer-action", "approve")), None)
            with LOCK:
                st = load_state()
                st["payments"][o["id"]] = {"provider": "paypal", "status": "open", "amountUsd": p["totalUsd"], "payment": p["code"], "visitId": body.get("visitId")}
                save_state(st)
            return self._json(200, {"id": o["id"], "approveUrl": approve})

        if path.startswith("/pay/api/paypal/capture/"):
            oid = path.rsplit("/", 1)[-1]
            tok = pp_token()
            status, c = http("POST", PP_BASE + "/v2/checkout/orders/%s/capture" % oid,
                             {"Authorization": "Bearer " + tok, "Content-Type": "application/json",
                              "PayPal-Request-Id": str(uuid.uuid4())}, {})
            if status not in (200, 201):
                issue = ((c.get("details") or [{}])[0].get("issue") if isinstance(c, dict) else None)
                if status == 422:
                    return self._json(402, {"error": "declined", "code": issue, "message": PAYPAL_ERRORS.get(issue, GENERIC_ERROR)})
                return self._json(502, {"error": "paypal_capture", "code": status, "message": GENERIC_ERROR})
            if c.get("status") != "COMPLETED":
                return self._json(402, {"error": "not_completed", "status": c.get("status"), "message": GENERIC_ERROR})
            with LOCK:
                st = load_state()
                pay = st["payments"].get(oid, {"provider": "paypal"})
                if pay.get("status") != "paid":
                    pay["status"] = "paid"
                    pay["reference"] = next_reference(st)
                    notify_paid(st, pay)
                    st["payments"][oid] = pay
                    save_state(st)
                reference = pay["reference"]
            return self._json(200, {"paid": True, "reference": reference})
        self._json(404, {"error": "not_found"})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8080), H).serve_forever()
