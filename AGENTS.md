# AGENTS.md — WalletCard Studio

Repositorio: https://github.com/Somospopups/WalletCard

## Antes de tocar nada
Leé `PUBLICAR_CAMBIOS.md` completo. Ese es el contrato de trabajo con el propietario:
- El propietario no programa ni usa terminal.
- Los cambios se entregan como ZIP con `PUBLICAR.bat` (doble clic publica).
- Versionado obligatorio: `VERSION` en `app.py` + `<meta name="wc-build">` en `static/index.html` deben coincidir.
- Nunca credenciales en el repo ni en el chat.

## Qué es
Estudio de tarjetas digitales profesionales que se guardan en Apple Wallet y Google Wallet.
- **Backend:** Flask (`app.py`) — diseños por cliente, generación de passes, pagos Mercado Pago
- **Frontend:** `static/index.html` (editor + 20 plantillas), `static/client.html` (página del cliente)
- **Datos:** `data/designs.json` (en runtime, NO se sube)
- **Secretos:** `.env` y `certs/` (NUNCA se suben; hay `.env.example`)

## Arranque local
```bash
pip install -r requirements.txt
cp .env.example .env
python app.py
```

## Verificación mínima
```bash
python -m py_compile app.py
python -c "import app; c=app.app.test_client(); assert c.get('/api/health').status_code==200; print('OK')"
```

## Protocolo de publicación
Ver `PUBLICAR_CAMBIOS.md`. Primera publicación: ZIP con proyecto completo + `PUBLICAR.bat` que clona, copia, commitea y pushea. Actualizaciones: ZIP con `cambio-vNNN.bundle` + BAT que cherry-pick y pushea.
