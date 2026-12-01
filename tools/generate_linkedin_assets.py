"""Genera los assets de LinkedIn: GIF de demo y carrusel PDF.

Uso:
    pip install pillow
    python tools/generate_linkedin_assets.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
LINKEDIN = ROOT / "linkedin"
SLIDES = LINKEDIN / "slides"
for carpeta in (ASSETS, LINKEDIN, SLIDES):
    carpeta.mkdir(parents=True, exist_ok=True)

FUENTES = [
    Path("C:/Windows/Fonts"),
    Path("/usr/share/fonts/truetype/dejavu"),
    Path("/System/Library/Fonts"),
]

NEGRO = (14, 22, 33)
TOPBAR = (23, 33, 43)
BURBUJA = (24, 37, 51)
AZUL = (42, 171, 238)
AZUL_OSCURO = (30, 143, 203)
VERDE = (46, 204, 113)
NARANJA = (243, 156, 18)
BLANCO = (255, 255, 255)
GRIS = (127, 145, 164)
GRIS_CLARO = (199, 210, 221)


def buscar_fuente(nombres, tamano):
    for nombre in nombres:
        for carpeta in FUENTES:
            ruta = carpeta / nombre
            if ruta.exists():
                return ImageFont.truetype(str(ruta), tamano)
    return ImageFont.load_default()


def fuente(tamano, negrita=False, emoji=False):
    if emoji:
        nombres = ["seguiemj.ttf", "NotoColorEmoji.ttf", "AppleColorEmoji.ttc"]
    elif negrita:
        nombres = ["segoeuib.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf"]
    else:
        nombres = ["segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf"]
    return buscar_fuente(nombres, tamano)


def envolver(draw, texto, f, ancho):
    lineas = []
    actual = ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if draw.textlength(prueba, font=f) <= ancho:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas


# ---------------------------------------------------------------------------
# GIF de demo
# ---------------------------------------------------------------------------
ANCHO, ALTO = 540, 960
MENSAJE = (
    "Ey! Frená un segundito y tomate un buen vaso de agua. "
    "Tu cuerpo te lo va a agradecer."
)
F_BURBUJA = fuente(23)
F_BOTON = fuente(22, emoji=True)
F_HORA = fuente(14)
F_TITULO = fuente(22, negrita=True)
F_SUB = fuente(15)
F_PEQUE = fuente(14)
F_EMOJI = fuente(24, emoji=True)

BAX, BAY, BAW = 26, 170, 400
PAD = 16
LINEAS = envolver(ImageDraw.Draw(Image.new("RGB", (1, 1))), MENSAJE, F_BURBUJA, BAW - 2 * PAD)
ALTO_LINEA = 30
ALTO_TEXTO = len(LINEAS) * ALTO_LINEA
ALTO_BOTON = 46
ALTO_BURBUJA = PAD + ALTO_TEXTO + 8 + 18 + 10 + ALTO_BOTON + PAD


def dibujar_chrome(draw):
    draw.rectangle((0, 0, ANCHO, 86), fill=TOPBAR)
    draw.text((16, 18), "‹", font=fuente(42), fill=BLANCO)
    draw.ellipse((30, 20, 66, 56), fill=AZUL)
    draw.text((38, 22), "💧", font=fuente(22, emoji=True), embedded_color=True)
    draw.text((80, 18), "Recordatorio de agua", font=F_TITULO, fill=BLANCO)
    draw.text((80, 50), "bot", font=F_SUB, fill=GRIS)
    chip = "Hoy"
    f = fuente(14)
    ancho = draw.textlength(chip, font=f)
    draw.rounded_rectangle(
        (ANCHO / 2 - ancho / 2 - 10, 104, ANCHO / 2 + ancho / 2 + 10, 132),
        radius=8,
        fill=BURBUJA,
    )
    draw.text((ANCHO / 2 - ancho / 2, 108), chip, font=f, fill=GRIS)


def dibujar_burbuja(draw, estado, dx=0):
    x = BAX + dx
    draw.rounded_rectangle((x, BAY, x + BAW, BAY + ALTO_BURBUJA), radius=20, fill=BURBUJA)
    y = BAY + PAD
    for linea in LINEAS:
        draw.text((x + PAD, y), linea, font=F_BURBUJA, fill=BLANCO)
        y += ALTO_LINEA
    draw.text((x + BAW - PAD - 38, y + 2), "12:00", font=F_HORA, fill=GRIS)
    boton_y = BAY + ALTO_BURBUJA - PAD - ALTO_BOTON
    boton_x = x + PAD
    boton_ancho = BAW - 2 * PAD
    if estado == "presionado":
        color = AZUL_OSCURO
    elif estado == "confirmado":
        color = VERDE
    else:
        color = AZUL
    draw.rounded_rectangle(
        (boton_x, boton_y, boton_x + boton_ancho, boton_y + ALTO_BOTON),
        radius=12,
        fill=color,
    )
    contenido = "✓ Listo" if estado == "confirmado" else "💧 Ya tomé agua"
    ancho = draw.textlength(contenido, font=F_BOTON)
    draw.text(
        (boton_x + (boton_ancho - ancho) / 2, boton_y + 10),
        contenido,
        font=F_BOTON,
        embedded_color=True,
    )


def dibujar_toast(img, alpha):
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(capa)
    x, y, ancho, alto = 60, ALTO - 180, ANCHO - 120, 64
    draw.rounded_rectangle((x, y, x + ancho, y + alto), radius=20, fill=(24, 37, 51, 240))
    draw.rounded_rectangle((x, y, x + 6, y + alto), radius=3, fill=VERDE + (255,))
    contenido = "💧 ¡Bien ahí! Seguí así."
    f = fuente(24, emoji=True)
    texto_ancho = draw.textlength(contenido, font=f)
    draw.text(
        (x + (ancho - texto_ancho) / 2, y + 15),
        contenido,
        font=f,
        embedded_color=True,
    )
    capa.putalpha(capa.getchannel("A").point(lambda a: int(a * alpha)))
    img.alpha_composite(capa)


def generar_gif():
    frames = []
    total = 50
    for i in range(total):
        aparicion = min(1.0, i / 8)
        estado = "normal"
        if 18 <= i < 22:
            estado = "presionado"
        elif i >= 22:
            estado = "confirmado"

        img = Image.new("RGBA", (ANCHO, ALTO), NEGRO + (255,))
        dibujar_chrome(ImageDraw.Draw(img))

        capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
        offset = int(-30 * (1 - aparicion))
        dibujar_burbuja(ImageDraw.Draw(capa), estado, dx=offset)
        capa.putalpha(capa.getchannel("A").point(lambda a, f=aparicion: int(a * f)))
        img.alpha_composite(capa)

        if 16 <= i < 24:
            avance = i - 16
            radio = 8 + avance * 5
            alpha = max(0, 130 - avance * 18)
            capa_ripple = Image.new("RGBA", img.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(capa_ripple)
            cx = BAX + BAW / 2
            cy = BAY + ALTO_BURBUJA - PAD - ALTO_BOTON / 2
            dr.ellipse(
                (cx - radio, cy - radio, cx + radio, cy + radio),
                outline=(255, 255, 255, alpha),
                width=3,
            )
            img.alpha_composite(capa_ripple)

        if i >= 26:
            dibujar_toast(img, min(1.0, (i - 26) / 8))

        marca = ImageDraw.Draw(img)
        texto = "Demo ilustrativa"
        ancho = marca.textlength(texto, font=F_PEQUE)
        marca.text((ANCHO / 2 - ancho / 2, ALTO - 34), texto, font=F_PEQUE, fill=GRIS)
        frames.append(img.convert("RGB"))

    frames[0].save(
        ASSETS / "demo.gif",
        save_all=True,
        append_images=frames[1:],
        duration=100,
        loop=0,
        optimize=True,
        disposal=2,
    )


# ---------------------------------------------------------------------------
# Carrusel
# ---------------------------------------------------------------------------
CW, CH = 1080, 1080


def nueva_slide():
    img = Image.new("RGB", (CW, CH), NEGRO)
    draw = ImageDraw.Draw(img)
    for y in range(CH):
        t = y / CH
        color = (int(14 + 8 * t), int(22 + 14 * t), int(33 + 20 * t))
        draw.line((0, y, CW, y), fill=color)
    return img


def decorar(img, numero):
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((80, 70, 150, 82), radius=6, fill=AZUL)
    f = fuente(26, negrita=True)
    txt = f"{numero}/7"
    ancho = draw.textlength(txt, font=f)
    draw.text((CW - 80 - ancho, 64), txt, font=f, fill=GRIS)
    draw.text((80, CH - 70), "bot-recordatorio-template", font=fuente(24), fill=GRIS)
    draw.text(
        (CW - 160, CH - 120),
        "💧",
        font=fuente(64, emoji=True),
        embedded_color=True,
    )


def titulo(draw, texto, y=140, tamano=72, color=BLANCO):
    f = fuente(tamano, negrita=True)
    for linea in envolver(draw, texto, f, CW - 160):
        draw.text((80, y), linea, font=f, fill=color)
        y += tamano + 12
    return y


def cuerpo(draw, lineas, y, tamano=38, color=GRIS_CLARO, espacio=14):
    f = fuente(tamano)
    for linea in lineas:
        for parte in envolver(draw, linea, f, CW - 160):
            draw.text((80, y), parte, font=f, fill=color)
            y += tamano + espacio
    return y


def caja(draw, x, y, texto, ancho=600, alto=78, color=AZUL):
    draw.rounded_rectangle(
        (x, y, x + ancho, y + alto), radius=16, fill=BURBUJA, outline=color, width=2
    )
    f = fuente(28, negrita=True)
    pos_x = x + (ancho - draw.textlength(texto, font=f)) / 2
    draw.text((pos_x, y + 24), texto, font=f, fill=BLANCO)


def flecha(draw, x, y1, y2, etiqueta):
    draw.line((x, y1, x, y2), fill=AZUL, width=3)
    draw.polygon([(x - 7, y2 - 8), (x + 7, y2 - 8), (x, y2)], fill=AZUL)
    f = fuente(22)
    draw.text((x + 20, (y1 + y2) / 2 - 14), etiqueta, font=f, fill=GRIS)


def slide_hook():
    img = nueva_slide()
    draw = ImageDraw.Draw(img)
    draw.text(
        (80, 150),
        "💧",
        font=fuente(120, emoji=True),
        embedded_color=True,
    )
    y = titulo(draw, "Hice un bot que me recuerda tomar agua.", y=330, tamano=66)
    draw.text((80, y + 30), "Lo interesante no fue el bot.", font=fuente(42, negrita=True), fill=AZUL)
    draw.text((80, CH - 170), "Swipe →", font=fuente(32, negrita=True), fill=BLANCO)
    decorar(img, 1)
    return img


def slide_problema():
    img = nueva_slide()
    draw = ImageDraw.Draw(img)
    y = titulo(draw, "El problema", y=180)
    cuerpo(
        draw,
        [
            "Se me olvidaba tomar agua.",
            "No quería pagar un servidor.",
            "Quería que funcione solo, todos los días.",
        ],
        y + 60,
        tamano=42,
        espacio=22,
    )
    decorar(img, 2)
    return img


def slide_solucion():
    img = nueva_slide()
    draw = ImageDraw.Draw(img)
    y = titulo(draw, "La solución", y=180)
    cuerpo(
        draw,
        [
            "GitHub Actions manda el recordatorio cada hora.",
            "Telegram lo entrega con un botón.",
            "223 mensajes distintos, sin repetir.",
            "Costo: $0/mes en free tiers.",
        ],
        y + 60,
        tamano=40,
        espacio=20,
    )
    decorar(img, 3)
    return img


def slide_arquitectura():
    img = nueva_slide()
    draw = ImageDraw.Draw(img)
    titulo(draw, "Arquitectura", y=160)
    x = 240
    caja(draw, x, 300, "GitHub Actions (cron)")
    flecha(draw, x + 300, 378, 430, "sendMessage")
    caja(draw, x, 430, "Telegram Bot API")
    flecha(draw, x + 300, 508, 560, "mensaje + botón")
    caja(draw, x, 560, "Usuario")
    flecha(draw, x + 300, 638, 690, "tap")
    caja(draw, x, 690, "Cloudflare Worker")
    flecha(draw, x + 300, 768, 820, "answerCallbackQuery")
    caja(draw, x, 820, "Telegram Bot API")
    decorar(img, 4)
    return img


def slide_incidente():
    img = nueva_slide()
    draw = ImageDraw.Draw(img)
    draw.text((80, 150), "🔒", font=fuente(90, emoji=True), embedded_color=True)
    y = titulo(draw, "El incidente", y=290, color=NARANJA)
    cuerpo(
        draw,
        [
            "Encontré un token real en el historial de git.",
            "Backup → reescritura de historia → force push.",
            "Rotación del token y escaneo de secretos.",
        ],
        y + 40,
        tamano=38,
        espacio=20,
    )
    draw.text(
        (80, y + 300),
        "“Funciona” no es lo mismo que “es seguro”.",
        font=fuente(36, negrita=True),
        fill=BLANCO,
    )
    decorar(img, 5)
    return img


def slide_decisiones():
    img = nueva_slide()
    draw = ImageDraw.Draw(img)
    y = titulo(draw, "Decisiones de ingeniería", y=170, tamano=62)
    cuerpo(
        draw,
        [
            "• Reintentos con backoff para 429/5xx.",
            "• Secretos fuera del código.",
            "• Tests + CI + actions pineadas por SHA.",
            "• Alertas si falla el envío.",
            "• Serverless en vez de VPS.",
        ],
        y + 50,
        tamano=38,
        espacio=20,
    )
    decorar(img, 6)
    return img


def slide_cta():
    img = nueva_slide()
    draw = ImageDraw.Draw(img)
    y = titulo(draw, "Resultado", y=170)
    draw.text(
        (80, y + 30),
        "Template público, listo para usar.",
        font=fuente(42, negrita=True),
        fill=AZUL,
    )
    draw.text((80, y + 120), "github.com/mati-d-s/bot-recordatorio-template", font=fuente(30), fill=GRIS_CLARO)
    draw.rounded_rectangle((80, y + 190, 560, y + 270), radius=18, fill=AZUL)
    draw.text((130, y + 214), "Use this template", font=fuente(36, negrita=True), fill=BLANCO)
    draw.text((80, y + 330), "¿Te sirve? Guardalo y compartilo.", font=fuente(34), fill=BLANCO)
    decorar(img, 7)
    return img


def generar_carrusel():
    slides = [
        slide_hook(),
        slide_problema(),
        slide_solucion(),
        slide_arquitectura(),
        slide_incidente(),
        slide_decisiones(),
        slide_cta(),
    ]
    for numero, slide in enumerate(slides, start=1):
        slide.save(SLIDES / f"slide-{numero:02d}.png")
    slides[0].save(
        LINKEDIN / "carrusel.pdf",
        "PDF",
        resolution=100.0,
        save_all=True,
        append_images=slides[1:],
    )


if __name__ == "__main__":
    generar_gif()
    generar_carrusel()
    print("Assets generados en assets/ y linkedin/")
