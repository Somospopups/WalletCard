"""
WalletCard Studio - Backend completo
- Guarda diseños por cliente (JSON)
- Genera pass.json Apple + intenta firmar .pkpass si tienes certificados
- Genera JWT Google Wallet si tienes Service Account
- Sirve el frontend + página pública del cliente
"""
import os, json, time, uuid, zipfile, io, hashlib, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from flask import Flask, request, jsonify, send_file, send_from_directory, abort
from flask_cors import CORS

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

VERSION = 'v004 · 30/11/2026'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
CERTS_DIR = os.path.join(BASE_DIR, 'certs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CERTS_DIR, exist_ok=True)
DB_FILE = os.path.join(DATA_DIR, 'designs.json')

# Config desde .env (lee archivo simple si existe)
def load_env():
    env = {}
    p = os.path.join(BASE_DIR, '.env')
    if os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            line=line.strip()
            if line and not line.startswith('#') and '=' in line:
                k,v=line.split('=',1)
                env[k.strip()]=v.strip().strip('"').strip("'")
    return env
ENV = load_env()
def cfg(k, default=''):
    return os.environ.get(k) or ENV.get(k) or default

APPLE_TEAM_ID = cfg('APPLE_TEAM_ID', 'TU_TEAM_ID')
APPLE_PASS_TYPE = cfg('APPLE_PASS_TYPE', 'pass.com.tuempresa.tarjetaprofesional')
APPLE_CERT_PEM = cfg('APPLE_CERT_PEM', 'certs/pass_cert.pem')
APPLE_KEY_PEM = cfg('APPLE_KEY_PEM', 'certs/pass_key.pem')
APPLE_WWDR_PEM = cfg('APPLE_WWDR_PEM', 'certs/wwdr.pem')
GOOGLE_SA_FILE = cfg('GOOGLE_SERVICE_ACCOUNT_FILE', 'certs/google-service-account.json')
GOOGLE_CLASS_ID = cfg('GOOGLE_CLASS_ID', 'TU_CLASE_ID')
GOOGLE_ISSUER_ID = cfg('GOOGLE_ISSUER_ID', '')

def load_db():
    if not os.path.exists(DB_FILE):
        return []
    try:
        return json.load(open(DB_FILE, encoding='utf-8'))
    except Exception:
        return []

def save_db(data):
    json.dump(data, open(DB_FILE,'w',encoding='utf-8'), ensure_ascii=False, indent=2)

def build_apple_pass(d):
    serial = "SN-" + str(int(time.time()))
    return {
        "formatVersion": 1,
        "passTypeIdentifier": APPLE_PASS_TYPE,
        "serialNumber": serial,
        "teamIdentifier": APPLE_TEAM_ID,
        "organizationName": d.get('empresa') or "Empresa",
        "description": f"Tarjeta profesional - {d.get('nombre','')}",
        "logoText": d.get('empresa') or "",
        "generic": {
            "primaryFields": [{"key":"name","label":"NOMBRE","value":d.get('nombre','')}],
            "secondaryFields": [
                {"key":"role","label":"CARGO","value":d.get('cargo','')},
                {"key":"company","label":"EMPRESA","value":d.get('empresa','')}
            ],
            "auxiliaryFields": [
                {"key":"phone","label":"TELÉFONO","value":d.get('telefono','')},
                {"key":"email","label":"EMAIL","value":d.get('email','')}
            ],
            "backFields": [
                {"key":"web","label":"WEB","value":d.get('web','')},
                {"key":"linkedin","label":"LINKEDIN","value":d.get('linkedin','')},
                {"key":"instagram","label":"INSTAGRAM","value":d.get('instagram','')},
                {"key":"address","label":"DIRECCIÓN","value":d.get('direccion','')}
            ]
        },
        "barcodes": [{"message": d.get('telefono') or d.get('email') or "contact", "format":"PKBarcodeFormatQR", "messageEncoding":"iso-8859-1"}]
    }

def try_sign_pkpass(pass_dict):
    """Intenta firmar .pkpass si existen certificados. Retorna (bytes, error_msg)"""
    cert = os.path.join(BASE_DIR, APPLE_CERT_PEM)
    key = os.path.join(BASE_DIR, APPLE_KEY_PEM)
    wwdr = os.path.join(BASE_DIR, APPLE_WWDR_PEM)
    if not (os.path.exists(cert) and os.path.exists(key) and os.path.exists(wwdr)):
        return None, "Faltan certificados en /certs (pass_cert.pem, pass_key.pem, wwdr.pem). Revisa SETUP_APPLE_GOOGLE.md"
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography import x509
        pass_json = json.dumps(pass_dict, ensure_ascii=False, separators=(',',':')).encode('utf-8')
        # manifest: hash de cada archivo
        manifest = { "pass.json": hashlib.sha1(pass_json).hexdigest() }
        manifest_json = json.dumps(manifest, separators=(',',':')).encode('utf-8')
        # firma del manifest con clave privada
        priv = serialization.load_pem_private_key(open(key,'rb').read(), password=None)
        signature = priv.sign(manifest_json, padding.PKCS1v15(), hashes.SHA1())
        # arma .pkpass (zip)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('pass.json', pass_json)
            z.writestr('manifest.json', manifest_json)
            z.writestr('signature', signature)
            # icon.png placeholder 1x1 transparente (reemplazar por logo real)
            z.writestr('icon.png', bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000a49444154789c6360000000020001e221bc330000000049454e44ae426082'))
        buf.seek(0)
        return buf.read(), None
    except Exception as e:
        return None, f"Error al firmar: {e}"

def _google_issuer():
    issuer = GOOGLE_ISSUER_ID or cfg('GOOGLE_CLASS_ID', '')
    if not issuer or issuer.startswith('TU_'):
        p = os.path.join(BASE_DIR, 'certs', 'issuer_id.txt')
        if os.path.exists(p):
            issuer = open(p, encoding='utf-8').read().strip()
    return issuer or ''

def build_google_payload(d):
    issuer = _google_issuer()
    class_id = f"{issuer}.tarjeta-personal" if issuer else "demo.tarjeta-personal"
    obj_id = f"{class_id}.{uuid.uuid4().hex[:10]}"
    color = (d.get('color1') or '#2563eb').lstrip('#')
    web = d.get('web') or ''
    if web and not web.startswith('http'):
        web = 'https://' + web
    def loc(v):
        return {"defaultValue": {"language": "es", "value": v or ''}}
    return {
        "genericClasses": [
            {"id": class_id, "issuerName": d.get('empresa') or 'Tarjeta Profesional'}
        ],
        "genericObjects": [
            {
                "id": obj_id,
                "classId": class_id,
                "state": "ACTIVE",
                "hexBackgroundColor": "#" + color,
                "cardTitle": loc(d.get('empresa') or 'Tarjeta Profesional'),
                "header": loc(d.get('nombre')),
                "subheader": loc(d.get('cargo')),
                "textModulesData": [
                    {"id": "contacto", "header": "CONTACTO",
                     "body": f"Tel: {d.get('telefono','')}\nEmail: {d.get('email','')}\nWeb: {d.get('web','')}"},
                    {"id": "redes", "header": "REDES",
                     "body": f"LinkedIn: {d.get('linkedin','')}\nInstagram: {d.get('instagram','')}"},
                    {"id": "direccion", "header": "DIRECCIÓN", "body": d.get('direccion','')}
                ],
                "barcode": {"type": "QR_CODE", "value": d.get('telefono') or d.get('email') or 'contacto'},
                "links": ([{"uri": web, "description": "Web"}] if web else [])
            }
        ]
    }

def try_google_jwt(payload):
    sa_path = os.path.join(BASE_DIR, GOOGLE_SA_FILE)
    if not os.path.exists(sa_path):
        return None, "Falta certs/google-service-account.json. Ejecuta PASO1-configurar-google.bat"
    if not _google_issuer():
        return None, "Falta tu Issuer ID. Ejecuta PASO1-configurar-google.bat"
    try:
        import jwt as pyjwt
        sa = json.load(open(sa_path, encoding='utf-8'))
        now = datetime.now(timezone.utc)
        claims = {
            "iss": sa.get("client_email"),
            "aud": "google",
            "origins": [],
            "typ": "savetowallet",
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(hours=1)).timestamp()),
            "payload": payload
        }
        token = pyjwt.encode(claims, sa.get("private_key"), algorithm="RS256")
        return f"https://pay.google.com/gp/v/save/{token}", None
    except ImportError:
        return None, "Falta librería PyJWT (pip install PyJWT cryptography). Revisa requirements.txt"
    except Exception as e:
        return None, f"Error Google JWT: {e}"

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/client/<cid>')
def client_page(cid):
    return send_from_directory(app.static_folder, 'client.html')

@app.route('/api/health')
def health():
    return jsonify({"ok":True, "apple_configured": os.path.exists(os.path.join(BASE_DIR, APPLE_CERT_PEM)), "google_configured": os.path.exists(os.path.join(BASE_DIR, GOOGLE_SA_FILE)), "mp_configured": bool(cfg('MP_ACCESS_TOKEN')), "time": datetime.now(timezone.utc).isoformat()})

@app.route('/api/designs', methods=['GET','POST'])
def designs():
    db = load_db()
    if request.method=='GET':
        return jsonify(db)
    data = request.get_json(force=True)
    item = {"id": str(uuid.uuid4())[:8], "created": datetime.now(timezone.utc).isoformat(), **data}
    db.insert(0, item)
    save_db(db)
    return jsonify(item), 201

@app.route('/api/designs/<cid>', methods=['GET','DELETE'])
def design_one(cid):
    db = load_db()
    item = next((x for x in db if x['id']==cid), None)
    if not item: abort(404)
    if request.method=='DELETE':
        db = [x for x in db if x['id']!=cid]
        save_db(db)
        return jsonify({"ok":True})
    return jsonify(item)

@app.route('/api/client/<cid>')
def client_api(cid):
    db = load_db()
    item = next((x for x in db if x['id']==cid), None)
    if not item: abort(404)
    return jsonify(item)

@app.route('/api/generate/apple', methods=['POST'])
def gen_apple():
    d = request.get_json(force=True)
    p = build_apple_pass(d)
    signed, err = try_sign_pkpass(p)
    if signed:
        return send_file(io.BytesIO(signed), mimetype='application/vnd.apple.pkpass', as_attachment=True, download_name='tarjeta.pkpass')
    return jsonify({"mode":"demo","pass_json":p,"warning":err,"next":"Coloca tus certificados en /certs y vuelve a intentar. Ver SETUP_APPLE_GOOGLE.md"})

@app.route('/api/generate/google', methods=['POST'])
def gen_google():
    d = request.get_json(force=True)
    payload = build_google_payload(d)
    link, err = try_google_jwt(payload)
    if link:
        return jsonify({"mode":"live","save_link":link})
    return jsonify({"mode":"demo","payload":payload,"warning":err,"next":"Coloca tu Service Account en certs/ y vuelve a intentar. Ver SETUP_APPLE_GOOGLE.md"})

# ---------- Mercado Pago (pagos online) ----------
@app.route('/api/mp/preference', methods=['POST'])
def mp_preference():
    """Crea una preferencia de pago en Mercado Pago y devuelve el init_point."""
    token = cfg('MP_ACCESS_TOKEN', '')
    base = cfg('APP_BASE_URL', 'http://localhost:5000').rstrip('/')
    body = request.get_json(force=True) or {}
    plan = body.get('plan', 'basico')
    amount = float(body.get('amount', 15000))
    title = body.get('title', 'Tarjeta digital WalletCard')
    if not token:
        return jsonify({
            "mode": "demo",
            "warning": "Falta MP_ACCESS_TOKEN en .env",
            "next": "Crea tu cuenta en https://mercadopago.com/developers → Tu app → Access Token de producción y ponlo en .env"
        })
    payload = {
        "items": [{
            "title": title,
            "quantity": 1,
            "unit_price": amount,
            "currency_id": "ARS",
            "id": plan
        }],
        "back_urls": {
            "success": base + "/?pago=ok",
            "failure": base + "/?pago=fail",
            "pending": base + "/?pago=pendiente"
        },
        "auto_return": "approved",
        "external_reference": f"{plan}-{int(time.time())}",
        "notification_url": base + "/api/mp/ipn",
        "metadata": {"plan": plan, "source": "walletcard-studio"}
    }
    req = urllib.request.Request(
        "https://api.mercadopago.com/checkout/preferences",
        data=json.dumps(payload).encode('utf-8'),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            pref = json.load(r)
        return jsonify({"mode": "live", "init_point": pref.get("init_point"), "id": pref.get("id")})
    except urllib.error.HTTPError as e:
        detail = e.read().decode('utf-8', 'replace')[:500]
        return jsonify({"mode": "error", "error": detail}), 502
    except Exception as e:
        return jsonify({"mode": "error", "error": str(e)}), 502

@app.route('/api/mp/ipn', methods=['GET', 'POST'])
def mp_ipn():
    """Webhook de Mercado Pago: registra las notificaciones de pago."""
    try:
        log = os.path.join(DATA_DIR, 'mp_ipn.log')
        with open(log, 'a', encoding='utf-8') as f:
            f.write(json.dumps({
                "t": datetime.now(timezone.utc).isoformat(),
                "qs": request.args.to_dict(),
                "body": request.get_json(silent=True) or {}
            }, ensure_ascii=False) + "\n")
    except Exception:
        pass
    return jsonify({"ok": True})

if __name__=='__main__':
    port = int(os.environ.get('PORT','5000'))
    print(f"🚀 WalletCard Studio {VERSION} en http://0.0.0.0:{port}")
    debug = cfg('DEBUG', 'true').lower() in ('1', 'true', 'yes')
    app.run(host='0.0.0.0', port=port, debug=debug)
