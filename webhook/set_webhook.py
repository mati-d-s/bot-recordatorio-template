import json
import os

import requests


def main():
    bot_token = os.environ["BOT_TOKEN"]
    webhook_url = os.environ["WEBHOOK_URL"]
    secret = os.environ["TELEGRAM_SECRET"]

    respuesta = requests.post(
        f"https://api.telegram.org/bot{bot_token}/setWebhook",
        json={
            "url": webhook_url,
            "secret_token": secret,
            "allowed_updates": ["message", "callback_query"],
        },
        timeout=10,
    )
    respuesta.raise_for_status()
    print(json.dumps(respuesta.json(), indent=2))


if __name__ == "__main__":
    main()
