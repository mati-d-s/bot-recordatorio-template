# Webhook de botones (Cloudflare Worker)

Este Worker recibe los clics de los botones «💧 Ya tomé agua» y los comandos
básicos del bot. Sin este servicio, los botones no responden: GitHub Actions no
puede escuchar los updates de Telegram.

## Requisitos

- Cuenta gratis de Cloudflare.
- Node.js y `wrangler`.

## Deploy

```bash
cd webhook
npm install -g wrangler
wrangler login
wrangler secret put BOT_TOKEN        # token de BotFather
wrangler secret put TELEGRAM_SECRET  # clave larga inventada (A-Z a-z 0-9 _ -)
wrangler deploy
```

Anotá la URL que imprime `wrangler`
(`https://recordatorio-agua-bot.<tu-subdominio>.workers.dev`).

## Registrar el webhook

Con el Worker deployado:

```bash
export BOT_TOKEN="tu_token"
export WEBHOOK_URL="https://recordatorio-agua-bot.<tu-subdominio>.workers.dev/webhook"
export TELEGRAM_SECRET="la_misma_clave_del_paso_anterior"
python webhook/set_webhook.py
```

Para verificar el estado:

```bash
curl -sS "https://api.telegram.org/bot<TOKEN>/getWebhookInfo"
```

## Seguridad

- El Worker valida el header `X-Telegram-Bot-Api-Secret-Token` contra
  `TELEGRAM_SECRET`.
- El token nunca se hardcodea: se carga como secret de Wrangler.

## Desactivar los botones

Si querés volver al modo solo-cron:

```bash
curl -sS "https://api.telegram.org/bot<TOKEN>/deleteWebhook"
```
