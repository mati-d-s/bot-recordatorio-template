import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

MENSAJES_PATH = Path(__file__).with_name("mensajes.json")
MAX_INTENTOS = 3


def cargar_mensajes(path=MENSAJES_PATH):
    with open(path, encoding="utf-8") as archivo:
        mensajes = json.load(archivo)
    if not isinstance(mensajes, list) or not mensajes:
        raise ValueError("mensajes.json debe contener una lista no vacia")
    return mensajes


def requerir_env(nombre):
    valor = os.environ.get(nombre)
    if not valor:
        raise SystemExit(f"Falta la variable de entorno {nombre}")
    return valor


def elegir_mensaje(mensajes):
    # Rotacion sin repeticiones: usa el numero de corrida de GitHub para que
    # cada envio muestre un mensaje distinto. Si se corre localmente, usa la
    # hora UTC como referencia.
    run_number = int(os.environ.get("GITHUB_RUN_NUMBER", "0"))
    run_attempt = int(os.environ.get("GITHUB_RUN_ATTEMPT", "0"))
    if run_number:
        indice = run_number + run_attempt
    else:
        indice = int(datetime.now(UTC).timestamp() // 3600)
    return mensajes[indice % len(mensajes)]


def construir_payload(chat_id, mensaje):
    return {
        "chat_id": chat_id,
        "text": mensaje,
        "reply_markup": {
            "inline_keyboard": [
                [{"text": "💧 Ya tomé agua", "callback_data": "tome_agua"}]
            ]
        },
    }


def enviar_mensaje(url, payload, intentos=MAX_INTENTOS):
    for intento in range(1, intentos + 1):
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            return response
        except requests.HTTPError as error:
            status = error.response.status_code if error.response is not None else None
            reintentar = status == 429 or (status is not None and status >= 500)
            if not reintentar or intento == intentos:
                raise
            espera = 2 ** intento
            print(f"Intento {intento} fallo con HTTP {status}. Reintento en {espera}s...")
            time.sleep(espera)
        except requests.RequestException as error:
            if intento == intentos:
                raise
            espera = 2 ** intento
            print(f"Intento {intento} fallo ({error}). Reintento en {espera}s...")
            time.sleep(espera)


def main():
    bot_token = requerir_env("BOT_TOKEN")
    chat_id = requerir_env("CHAT_ID")
    mensaje = elegir_mensaje(cargar_mensajes())
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    enviar_mensaje(url, construir_payload(chat_id, mensaje))
    print(f"Mensaje enviado: {mensaje}")


if __name__ == "__main__":
    main()
