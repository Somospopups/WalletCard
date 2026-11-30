"""
Genera enlace Google Wallet desde un JSON de diseño.
Uso:
  python scripts/generate_google_jwt.py diseno.json certs/google-service-account.json TU_CLASE_ID
"""
import sys, json
from datetime import datetime, timezone, timedelta
import jwt as pyjwt

def main():
    if len(sys.argv)!=4:
        print(__doc__); sys.exit(1)
    diseno = json.load(open(sys.argv[1], encoding='utf-8'))
    sa = json.load(open(sys.argv[2], encoding='utf-8'))
    class_id = sys.argv[3]
    payload = {"genericPass": {
        "id": f"{class_id}.demo{int(datetime.now().timestamp())}",
        "classId": class_id, "genericType": "GENERIC",
        "cardBackgroundColor": "#" + (diseno.get('color1') or "#2563eb").replace("#",""),
        "texts": {"header":"Tarjeta profesional","subheader":diseno.get('empresa',''),"primaryValue":diseno.get('nombre',''),"secondaryValue":diseno.get('cargo','')},
        "barcode": {"type":"QR_CODE","value": diseno.get('telefono') or diseno.get('email') or ""},
        "links": [{"uri": "https://"+diseno.get('web','').replace("https://","") if diseno.get('web') else "https://example.com", "description":"Web"}]
    }}
    now = datetime.now(timezone.utc)
    token = pyjwt.encode({"iss":sa["client_email"],"aud":"google","typ":"jwt","exp":int((now+timedelta(hours=1)).timestamp()),"iat":int(now.timestamp()),"payload":payload}, sa["private_key"], algorithm="RS256")
    print(f"https://wallet.google.com/gp/v/savepass/{token}")

if __name__=='__main__':
    main()
