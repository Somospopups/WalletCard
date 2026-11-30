# Cobrar con Mercado Pago — Paso a paso (10 minutos)

## 1. Crea tu cuenta
1. Entra a https://www.mercadopago.com.ar/developers → **Tu cuenta** → regístrate (si ya tienes cuenta, loguéate)
2. Ve a **Tu app** → **Crear aplicación** → nombre: `WalletCard Studio`

## 2. Obtén tus credenciales
1. Dentro de tu app, pestaña **Credentials**
2. Copia el **Access Token de PRODUCCIÓN** (no el de test)
3. Copia también la **Public Key** (opcional)

## 3. Configura el backend
```bash
cd wallet-business
cp .env.example .env   # si no lo hiciste
```
Edita `.env` y pega:
```
MP_ACCESS_TOKEN=APP_USR-xxxxx...
MP_PUBLIC_KEY=APP_USR-xxxxx...
APP_BASE_URL=https://tu-app.up.railway.app   # tu URL real cuando publiques
```

## 4. Reinicia y verifica
```bash
python app.py
# abre http://localhost:5000/api/health  → mp_configured: true
```
En la app verás: **💳 Pagos Mercado Pago ACTIVOS** ✅

## 5. Cómo cobra
- Tus clientes ven los 3 planes con botón **"💳 Pagar con Mercado Pago"**
- Se abre el checkout de MP (tarjeta, transferencia, Mercado Pago, cuotas)
- Cuando pagan, MP te avisa y el dinero entra a tu cuenta MP
- Aviso por webhook en `data/mp_ipn.log` (prueba de pago recibido)

## 6. (Opcional) Webhooks automáticos
Para confirmar pagos en tiempo real:
1. En tu app MP → **Webhooks** → **Agregar**
2. URL: `https://tu-app.../api/mp/ipn`
3. Evento: **Pagos** → guardar

## Notas
- MP cobra ~4.4% + IVA por venta (ver tarifas vigentes en mercadopago.com.ar)
- En modo test (Access Token de prueba) los pagos no son reales — úsalo para probar
- Los precios en la app son ARS: $15.000 / $29.000 / $49.000 — cámbialos en `static/index.html` si quieres
