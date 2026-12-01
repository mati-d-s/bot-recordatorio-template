# 💧 Bot Recordatorio de Agua

[![CI](https://github.com/mati-d-s/bot-recordatorio-template/actions/workflows/ci.yml/badge.svg)](https://github.com/mati-d-s/bot-recordatorio-template/actions/workflows/ci.yml)

Template de bot de Telegram que te recuerda tomar agua una vez por hora, usando
**GitHub Actions** para el envío y **Cloudflare Workers** para los botones. Sin
servidor propio y con costo $0 en free tiers.

> Este repositorio es un template. Usá **Use this template** y configurá tus
> propios secretos. Viene **sin `schedule`** para no enviar mensajes por
> accidente.

## Demo

![Demo: llega el recordatorio por Telegram, se toca «Ya tomé agua» y el bot confirma](assets/demo.gif)

La demo es ilustrativa y se genera con `python tools/generate_linkedin_assets.py`.

## Qué incluye

- 223 mensajes distintos en `mensajes.json`, sin repetir hasta agotar la lista.
- Botón «💧 Ya tomé agua» con confirmación vía webhook.
- Reintentos con backoff para `429` y `5xx`.
- Validación de variables de entorno con mensajes claros.
- CI con `ruff`, `pytest` y chequeo de sintaxis del Worker.
- Workflow con `permissions`, `concurrency` y `timeout`.
- Alerta a Telegram si falla el envío.
- Dependabot y actions pineadas por SHA.

## Arquitectura

```mermaid
flowchart LR
    GH[GitHub Actions<br/>cron cada hora] -->|sendMessage| TG[Telegram Bot API]
    TG -->|mensaje con botón| U[Usuario]
    U -->|tap «Ya tomé agua»| TG
    TG -->|webhook| W[Cloudflare Worker]
    W -->|answerCallbackQuery| TG
```

## Cómo usarlo

### 1. Crear el bot

1. Hablá con [@BotFather](https://t.me/BotFather).
2. Enviá `/newbot` y seguí los pasos.
3. Guardá el **token**.

### 2. Obtener el chat ID

Usá [@userinfobot](https://t.me/userinfobot) o la API de Telegram para obtener el
`chat_id` de la conversación de destino.

### 3. Configurar los secretos

En el repositorio: **Settings → Secrets and variables → Actions → New repository
secret**.

| Nombre      | Valor                         |
|-------------|-------------------------------|
| `BOT_TOKEN` | El token que te dio BotFather |
| `CHAT_ID`   | El chat ID de destino         |

### 4. Probar

1. Andá a **Actions → Recordatorio para tomar agua**.
2. Tocá **Run workflow**.

### 5. Activar el schedule

Editá `.github/workflows/cron.yml` y descomentá:

```yaml
on:
  schedule:
    - cron: '0 0-2,11-23 * * *'
  workflow_dispatch:
```

Ese cron corre cada hora de **08:00 a 23:00 de Argentina (UTC-3)**.

## Botones (opcional)

El botón necesita recibir el clic por webhook. El handler está en `webhook/` y
corre como **Cloudflare Worker** (gratis). Las instrucciones de deploy y de
registro del webhook están en [`webhook/README.md`](webhook/README.md).

> Si no deployás el Worker, los mensajes llegan igual: solo el botón no responde.

## Estructura

```
.
├── .github/
│   ├── dependabot.yml
│   └── workflows/
│       ├── cron.yml
│       └── ci.yml
├── assets/
│   └── demo.gif
├── docs/
│   └── index.html
├── linkedin/
│   ├── carrusel.pdf
│   ├── post.md
│   └── slides/
├── tools/
│   └── generate_linkedin_assets.py
├── .env.example
├── mensajes.json
├── notificacion.py
├── tests/
├── webhook/
│   ├── worker.mjs
│   ├── wrangler.toml
│   ├── set_webhook.py
│   └── README.md
├── requirements.txt
├── ruff.toml
├── LICENSE
└── README.md
```

## Decisiones de diseño

- **`requests` en vez de `python-telegram-bot`**: el envío es un `POST` simple y
  la versión 13 de la librería falla en Python 3.11+.
- **Cloudflare Worker en vez de un VPS**: no hay servidor que mantener y el free
  tier alcanza para un webhook de botones.
- **`mensajes.json` en vez de base de datos**: el contenido cambia seguido y no
  necesita estado.
- **Rotación por `GITHUB_RUN_NUMBER` en vez de `random`**: evita repetir
  mensajes y no requiere persistir estado.
- **Sin `schedule` por defecto**: un template no debería enviar mensajes sin
  configurar.

## Desarrollo

Requisitos: Python 3.11+.

```bash
pip install -r requirements.txt pytest ruff
ruff check .
python -m pytest -q
```

## Uso local

```bash
pip install -r requirements.txt
export BOT_TOKEN="tu_token"
export CHAT_ID="tu_chat_id"
python notificacion.py
```

En Windows (PowerShell):

```powershell
$env:BOT_TOKEN = "tu_token"
$env:CHAT_ID = "tu_chat_id"
python notificacion.py
```

## Kit de LinkedIn

Material para presentar el proyecto como *case study*:

- `linkedin/carrusel.pdf` — carrusel de 7 slides (1080×1080).
- `assets/demo.gif` — demo de 5 s con el mensaje y el botón.
- `docs/index.html` — dashboard estático con las métricas y la actividad del repo.
- `linkedin/post.md` — guion del carrusel, texto del post y checklist.

Se regeneran con:

```bash
pip install pillow
python tools/generate_linkedin_assets.py
```

## Licencia

[MIT](LICENSE).
