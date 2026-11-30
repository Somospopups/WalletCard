# WalletCard Studio — TODO INCLUIDO

🌐 **Estudio online:** https://somospopups.github.io/WalletCard/ (GitHub Pages, se actualiza con cada publicación — si la raíz muestra este README, esperá 1 minuto o abrí `/static/index.html`)

## Qué tienes aquí
- **App modelo** (`static/index.html`): editor + **20 plantillas** + vista previa + guardar diseños separados + exportar PNG/Apple/Google + precios + **botones de pago Mercado Pago**
- **Backend** (`app.py`): guarda clientes en `data/designs.json`, firma Apple/Google si tienes certificados, **crea preferencias de pago Mercado Pago**, sirve página pública `/client/<id>`
- **Página del cliente** (`static/client.html`): link que le mandas por WhatsApp para que guarde la tarjeta con 1 clic
- **Scripts** (`scripts/`): firma manual de `.pkpass` y generación de JWT Google
- **Guías**: `SETUP_APPLE_GOOGLE.md` (certificados), `SETUP_MERCADOPAGO.md` (cobros), `DEPLOY.md` (publicar en internet: Railway/Render/VPS)
- **Deploy listo**: `Procfile`, `render.yaml`, `Dockerfile`, `.gitignore`

## Cómo correrlo (local)
```bash
cd wallet-business
pip install -r requirements.txt
cp .env.example .env   # completa tus IDs cuando los tengas
python app.py
# abre http://localhost:5000
```

## Cómo vender
1. Cliente te manda: nombre, cargo, empresa, tel, email, web, redes, logo
2. Lo cargas en la app, eliges plantilla, guardas el diseño
3. Le mandas: PNG + link `/client/<id>` (y el pass firmado cuando tengas certificados)
4. Cobras: Básico $15.000 / Pro $29.000 / Premium $49.000 (ajusta a tu mercado)

## Estructura
```
wallet-business/
  app.py
  requirements.txt
  .env.example
  static/index.html
  static/client.html
  scripts/sign_pkpass.py
  scripts/generate_google_jwt.py
  data/ (se crea solo)
  certs/ (pon tus certificados aquí)
  SETUP_APPLE_GOOGLE.md
```

## Estado actual
✅ Todo funciona en **modo demo** sin certificados (descarga pass.json + PNG + página cliente)
✅ Cuando pongas tus certificados en `certs/`, el backend firma solo y genera `.pkpass` + enlace Google reales
⚠️ Los certificados son cuentas a tu nombre (Apple Developer + Google Cloud) — nadie más puede crearlos por ti. La guía te dice exactamente qué hacer.
