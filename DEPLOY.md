# Publicar en internet — 4 opciones (de más fácil a más pro)

Tu app ya funciona en local. Para vender de verdad necesitas una URL pública.

## Opción 0 — GitHub Pages (ya activa, gratis, se actualiza sola)

El workflow `.github/workflows/pages.yml` publica el **estudio** en:
**https://somospopups.github.io/WalletCard/**

- Cada vez que corrés `PUBLICAR.bat`, la web se actualiza en ~1 minuto
- Funciona: editor, 20 plantillas, PNG, pass.json local, diseños en el navegador
- NO puede: pagos Mercado Pago, passes firmados, páginas de cliente compartidas (eso necesita servidor)
- Activación (una sola vez): **Settings → Pages → Source: GitHub Actions**

---

## Opción A — Railway (la más fácil, ~5 minutos)

1. Sube la carpeta `wallet-business` a un repositorio en **GitHub**
2. Entra a https://railway.app → **New Project → Deploy from GitHub repo**
3. Railway detecta Python solo: en **Settings → Start Command** pon:
   ```
   gunicorn app:app --bind 0.0.0.0:$PORT --workers 2
   ```
4. En **Variables** agrega: `DEBUG=false`, `MP_ACCESS_TOKEN`, `APP_BASE_URL` (tu URL de Railway), `APPLE_TEAM_ID`, etc.
5. Deploy → te da una URL pública → **¡listo!**
6. Vuelve a `.env` y pon `APP_BASE_URL=https://tu-app.up.railway.app` para que Mercado Pago vuelva bien

Costo: desde gratis (se duerme tras inactividad) hasta ~USD 5/mes con plan activo.

---

## Opción B — Render (también muy fácil)

1. Sube el repo a GitHub
2. Entra a https://render.com → **New → Web Service**
3. Conecta tu repo. Render usa `render.yaml` que ya dejé listo:
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app --bind 0.0.0.0:$PORT`
   - Disco persistente montado en `data/` (tus diseños no se borran)
4. Agrega variables de entorno (`MP_ACCESS_TOKEN`, `APP_BASE_URL`, etc.)
5. Deploy → URL pública

Costo: plan gratis con límites, o ~USD 7/mes para uso real.

---

## Opción C — VPS propio (control total, lo más barato a largo plazo)

```bash
# Ej: DigitalOcean / Linode / Hetzner (~USD 4-6/mes)
sudo apt update && sudo apt install -y python3-pip nginx git
git clone https://github.com/TU-USUARIO/wallet-business.git
cd wallet-business
pip3 install -r requirements.txt
pip3 install gunicorn
# configura .env con tus variables

# Corre con gunicorn como servicio
sudo nano /etc/systemd/system/walletcard.service
```
Contenido del servicio:
```ini
[Unit]
Description=WalletCard Studio
After=network.target

[Service]
WorkingDirectory=/root/wallet-business
ExecStart=/usr/bin/gunicorn app:app --bind 127.0.0.1:5000 --workers 2
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl enable walletcard
sudo systemctl start walletcard
```
Luego nginx + Let's Encrypt para HTTPS (certbot gratis).

---

## Después de publicar — checklist
- [ ] `https://tu-url/api/health` → `ok: true`
- [ ] `APP_BASE_URL` actualizado en variables de entorno
- [ ] Mercado Pago en modo producción (`MP_ACCESS_TOKEN` de producción)
- [ ] Certificados Apple/Google en `certs/` (o vía variables de entorno en el host)
- [ ] Diseño de prueba guardado + página del cliente abriéndose
- [ ] (Opcional) dominio propio tipo `tunegocio.com`

## Seguridad
- `.env` y `certs/` NUNCA se suben a GitHub (ya está en `.gitignore`)
- En producción `DEBUG=false`
- Backups: exporta `data/designs.json` periódicamente
