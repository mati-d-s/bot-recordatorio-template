import json
from pathlib import Path

import pytest
import requests

import notificacion


def test_mensajes_unicos_y_suficientes():
    mensajes = notificacion.cargar_mensajes()
    assert len(mensajes) > 200
    assert len(mensajes) == len(set(mensajes))


def test_mensajes_json_es_lista_de_textos():
    ruta = Path(__file__).resolve().parents[1] / "mensajes.json"
    mensajes = json.loads(ruta.read_text(encoding="utf-8"))
    assert isinstance(mensajes, list)
    assert mensajes
    assert all(isinstance(mensaje, str) and mensaje.strip() for mensaje in mensajes)


def test_mensajes_no_vacios_y_dentro_del_limite():
    mensajes = notificacion.cargar_mensajes()
    assert all(mensaje.strip() for mensaje in mensajes)
    assert all(len(mensaje) <= 4096 for mensaje in mensajes)


def test_payload_incluye_boton_de_confirmacion():
    payload = notificacion.construir_payload("123", "hola")
    assert payload["chat_id"] == "123"
    assert payload["text"] == "hola"
    boton = payload["reply_markup"]["inline_keyboard"][0][0]
    assert boton["callback_data"] == "tome_agua"


def test_requerir_env_falla_si_falta(monkeypatch):
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    with pytest.raises(SystemExit):
        notificacion.requerir_env("BOT_TOKEN")


def test_requerir_env_devuelve_el_valor(monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "token-de-prueba")
    assert notificacion.requerir_env("BOT_TOKEN") == "token-de-prueba"


def test_rotacion_no_repite_consecutivos(monkeypatch):
    mensajes = notificacion.cargar_mensajes()
    vistos = []
    for numero in range(1, 10):
        monkeypatch.setenv("GITHUB_RUN_NUMBER", str(numero))
        monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
        vistos.append(notificacion.elegir_mensaje(mensajes))
    assert len(set(vistos)) == len(vistos)


class RespuestaFalsa:
    def __init__(self, status_code=200):
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            error = requests.HTTPError(f"HTTP {self.status_code}")
            error.response = self
            raise error


def test_enviar_mensaje_reintenta_y_termina_bien(monkeypatch):
    respuestas = [RespuestaFalsa(500), RespuestaFalsa(200)]
    llamadas = []

    def post_falso(url, json, timeout):
        llamadas.append({"url": url, "json": json, "timeout": timeout})
        return respuestas[len(llamadas) - 1]

    monkeypatch.setattr(notificacion.requests, "post", post_falso)
    monkeypatch.setattr(notificacion.time, "sleep", lambda _segundos: None)

    respuesta = notificacion.enviar_mensaje("https://example.test", {"texto": "hola"})

    assert respuesta.status_code == 200
    assert len(llamadas) == 2
    assert llamadas[0]["timeout"] == 10


def test_enviar_mensaje_no_reintenta_error_de_cliente(monkeypatch):
    def post_falso(url, json, timeout):
        return RespuestaFalsa(400)

    monkeypatch.setattr(notificacion.requests, "post", post_falso)
    monkeypatch.setattr(notificacion.time, "sleep", lambda _segundos: None)

    with pytest.raises(requests.HTTPError):
        notificacion.enviar_mensaje("https://example.test", {"texto": "hola"})
