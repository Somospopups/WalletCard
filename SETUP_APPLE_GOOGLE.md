# Guía paso a paso — Certificados Apple + Google

> Esto es lo ÚNICO que solo tú puedes hacer (son cuentas a tu nombre con pago e identidad). Todo el código ya está listo.

## 🍎 Apple Wallet (iPhone)

1. Entra a https://developer.apple.com y crea cuenta **Apple Developer Program** (USD 99/año, pago con tarjeta).
2. Ve a **Certificates, Identifiers & Profiles** → **Identifiers** → **+** → **Pass Type IDs** → crea uno, ej: `pass.com.tuempresa.tarjetaprofesional`
3. Ve a **Certificates** → **+** → **Apple Pass Type Certificate** → selecciona tu Pass Type ID → genera → descarga el `.cer`
4. Convierte el `.cer` + clave a `.pem`:
   ```bash
   # En Mac: abre Keychain, exporta tu certificado + clave como .p12, luego:
   openssl pkcs12 -in certificado.p12 -clcerts -nokeys -out certs/pass_cert.pem
   openssl pkcs12 -in certificado.p12 -nocerts -nodes -out certs/pass_key.pem
   # Descarga WWDR desde https://www.apple.com/certificate-transparency/ y guárdalo como certs/wwdr.pem
   ```
5. Completa `.env` con tu **Team ID** y **Pass Type ID**.
6. Reinicia el backend: `python app.py` → ahora genera `.pkpass` firmados reales.

## 🤖 Google Wallet (Android)

1. Entra a https://console.cloud.google.com → crea proyecto (ej: `walletcard-studio`)
2. Activa **Google Wallet API** (APIs & Services → Enable APIs)
3. Ve a **APIs & Services → Credentials → Create Credentials → Service Account** → crea uno → **Keys → Add Key → JSON** → descarga el archivo
4. Guarda ese JSON como `certs/google-service-account.json`
5. En Google Wallet Center (https://pay.google.com/wallet) crea una **Class** (tipo Generic) y copia su **Class ID**
6. Completa `.env` con `GOOGLE_CLASS_ID`
7. Reinicia el backend → ahora genera enlaces `wallet.google.com/gp/v/savepass/...` reales

## ✅ Verificación
- Abre `http://localhost:5000/api/health` → debe decir `apple_configured: true` y/o `google_configured: true`
- Crea un diseño de prueba, pulsa Apple/Google → debe descargar `.pkpass` o abrir el enlace

## 🚀 Publicarlo en internet (para vender)
- **Railway / Render / Fly.io**: sube la carpeta, comando `gunicorn app:app`, variable `PORT`
- **VPS propio**: `pip install gunicorn && gunicorn app:app --bind 0.0.0.0:5000`
- Ponle dominio propio (ej: `tarjetas.tunegocio.com`) + HTTPS (Let's Encrypt)

## 💰 Cobros (opcional)
- Mercado Pago / Stripe: crea links de pago para cada plan y pégalos en la sección de precios del `index.html`
