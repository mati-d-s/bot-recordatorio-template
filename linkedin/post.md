# Kit de LinkedIn

Material listo para publicar el proyecto como *case study*: carrusel, post y demo.

## Contenido

| Archivo | Para qué |
|---|---|
| `carrusel.pdf` | Carrusel de 7 slides (formato cuadrado 1080×1080) |
| `slides/slide-01..07.png` | Las slides sueltas, por si querés reordenar o retocar una |
| `../assets/demo.gif` | GIF de 5 s con el mensaje llegando y el botón respondiendo |
| `post.md` | Este archivo: guion y texto del post |

Todo se regenera con:

```bash
pip install pillow
python tools/generate_linkedin_assets.py
```

## Guion del carrusel

1. **Hook** — “Hice un bot que me recuerda tomar agua. Lo interesante no fue el bot.”
2. **El problema** — se me olvidaba tomar agua, no quería pagar un servidor.
3. **La solución** — GitHub Actions + Telegram + 223 mensajes rotando, $0/mes.
4. **Arquitectura** — el diagrama de 5 cajas: cron → Telegram → usuario → Worker → Telegram.
5. **El incidente** — el token real en el historial de git y cómo se limpió.
6. **Decisiones de ingeniería** — reintentos, secretos, tests, alertas, serverless.
7. **CTA** — template público + “Use this template”.

Ese orden importa: el gancho primero, el conflicto en el medio y el pedido al final.

## Post (texto)

> Hice un bot que me recuerda tomar agua cada hora. Parece trivial, pero terminó
> siendo un ejercicio de ingeniería.
>
> Lo más interesante no fue el bot: fue encontrar un **token real de Telegram
> escondido en el historial de git**. El repo estaba por pasar a público.
>
> Lo que hice:
> → backup completo del historial
> → reescritura a un único commit limpio
> → verificación de que el token no quedara en ninguna ref
> → force push y rotación del token
>
> Aprendí que “funciona” no es lo mismo que “es seguro”.
>
> El resto del proyecto:
> • GitHub Actions como scheduler (cron cada hora, 08 a 23 h)
> • 223 mensajes que rotan sin repetirse
> • Reintentos con backoff para 429 y 5xx
> • CI con ruff + pytest y actions pineadas por SHA
> • Cloudflare Worker para los botones “💧 Ya tomé agua”
> • Costo: $0/mes, cero servidores
>
> Lo dejé como template público por si a alguien le sirve:
> github.com/mati-d-s/bot-recordatorio-template
>
> #Python #GitHubActions #Serverless #Seguridad #DevOps

## Checklist antes de publicar

- [ ] Verificar que el repo no tenga datos personales (chat ID, nombre, mensajes privados).
- [ ] Confirmar que el token fue rotado en BotFather.
- [ ] Subir el carrusel como **documento PDF** (no como imágenes sueltas): LinkedIn lo
      muestra como carrusel y tiene más alcance que un post de texto.
- [ ] Adjuntar `demo.gif` en el primer comentario (los GIF en el post se comprimen mal).
- [ ] Responder los primeros comentarios en la primera hora.
- [ ] Repetir el link en el primer comentario, no solo en el texto.

## Qué NO publicar

- El chat ID, el token (ni “parcialmente tapado”) o capturas de conversaciones reales.
- El nombre del repo operativo privado.
- Métricas inventadas: las del carrusel salen del código (223 mensajes, 16 envíos/día,
  ventana 08–23 ART).
