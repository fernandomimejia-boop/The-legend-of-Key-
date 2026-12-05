"""Genera arte pixel original para el palacio. Solo este script requiere Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw
import random
import hashlib
import sys

SALIDA = Path(__file__).parent
ESCALA = 2

PALETAS = {
    "palacio": ("#293b48", "#344b54", "#3b555c", "#172b37", "#62777b", "#a89c76"),
    "bosque": ("#223d3b", "#2b5145", "#36614b", "#18322f", "#648663", "#a69e70"),
    "agua": ("#193c53", "#24536c", "#2c6178", "#142c46", "#5d96a2", "#b4a477"),
    "biblioteca": ("#473733", "#56433a", "#604b3e", "#2e2629", "#927660", "#c3a479"),
    "jefe": ("#332b4f", "#42335c", "#514067", "#211d38", "#8f73a3", "#c2a36c"),
}


def rect(d, box, color):
    d.rectangle(box, fill=color)


def generar_sala(tema, colores):
    suelo, variacion, claro, sombra, borde, oro = colores
    im = Image.new("RGB", (360, 220), suelo)
    d = ImageDraw.Draw(im)
    rng = random.Random(tema)
    # Baldosas escalonadas: sin suavizado, igual que las consolas de 16 bits.
    for fila, y in enumerate(range(18, 205, 20)):
        for col, x in enumerate(range(18 - (fila % 2) * 10, 350, 20)):
            tono = [suelo, variacion, claro, suelo][rng.randrange(4)]
            rect(d, (x, y, x + 19, y + 19), tono)
            d.line((x, y + 19, x + 19, y + 19), fill=sombra)
            d.line((x + 19, y, x + 19, y + 19), fill=sombra)
            if rng.randrange(8) == 0:
                d.line((x + 6, y + 6, x + 10, y + 7, x + 13, y + 5), fill=borde)
    # Pared doble y contrafuertes.
    for a in ((0, 0, 359, 18), (0, 201, 359, 219),
              (0, 0, 18, 219), (341, 0, 359, 219)):
        rect(d, a, sombra)
    for y in (0, 201):
        for x in range(0, 360, 26):
            rect(d, (x + 1, y + 3, x + 23, y + 12), borde)
            rect(d, (x + 3, y + 3, x + 20, y + 5), claro)
    for x in (0, 341):
        for y in range(18, 204, 24):
            rect(d, (x + 3, y + 2, x + 13, y + 22), borde)
            rect(d, (x + 4, y + 3, x + 10, y + 6), claro)
    # Alfombra y medallón central en tonos de cada sala.
    rect(d, (108, 48, 252, 172), sombra)
    rect(d, (112, 52, 248, 168), variacion)
    d.rectangle((115, 55, 245, 165), outline=oro, width=2)
    d.rectangle((120, 60, 240, 160), outline=borde, width=1)
    d.polygon([(180, 70), (212, 110), (180, 150), (148, 110)],
              fill=suelo, outline=oro)
    d.polygon([(180, 85), (198, 113), (162, 113)], fill=oro)
    d.polygon([(161, 117), (179, 117), (179, 139)], fill=oro)
    d.polygon([(182, 117), (199, 117), (182, 139)], fill=oro)
    # Columnas, luminarias, plantas y detalles específicos por zona.
    for x in (48, 292):
        for y in (46, 144):
            rect(d, (x - 9, y + 3, x + 12, y + 19), sombra)
            rect(d, (x - 8, y, x + 9, y + 15), borde)
            rect(d, (x - 7, y, x + 8, y + 3), claro)
            rect(d, (x - 4, y + 5, x + 5, y + 11), variacion)
            rect(d, (x - 11, y + 15, x + 12, y + 19), sombra)
    for x in (32, 328):
        for y in (35, 182):
            rect(d, (x - 4, y + 5, x + 5, y + 17), "#694b35")
            rect(d, (x - 6, y + 3, x + 7, y + 6), oro)
            d.polygon([(x - 4, y + 2), (x, y - 11), (x + 4, y + 2)],
                      fill="#ffac49")
            rect(d, (x - 2, y - 3, x + 1, y + 3), "#fff0a0")
    if tema == "bosque":
        for x, y in ((77, 105), (278, 111), (90, 181), (265, 35)):
            for dx, dy in ((0, 0), (4, -3), (-4, -2), (1, -7)):
                d.ellipse((x + dx - 5, y + dy - 5, x + dx + 5, y + dy + 5),
                          fill="#528b55")
            rect(d, (x - 2, y + 2, x + 2, y + 7), "#785e3e")
    elif tema == "agua":
        for x, y in ((81, 92), (271, 94), (77, 156), (275, 158)):
            rect(d, (x - 18, y - 8, x + 18, y + 8), "#296b89")
            d.line((x - 14, y + 1, x - 4, y - 2, x + 7, y + 1, x + 15, y - 2),
                   fill="#70beca", width=2)
    elif tema == "biblioteca":
        for x in (73, 272):
            for y in (68, 140):
                rect(d, (x - 15, y - 15, x + 15, y + 15), "#2b242a")
                for i, color in enumerate(("#aa6953", "#c5a576", "#647ea0",
                                           "#728b58", "#b96e5b")):
                    rect(d, (x - 12 + i * 5, y - 12, x - 9 + i * 5, y + 9), color)
                rect(d, (x - 16, y + 9, x + 16, y + 12), "#a27650")
    elif tema == "jefe":
        for x, y in ((83, 76), (277, 76), (83, 151), (277, 151)):
            d.polygon([(x, y - 14), (x + 12, y), (x, y + 14), (x - 12, y)],
                      fill="#995ab6", outline="#d7a6e7")
            rect(d, (x - 2, y - 5, x + 2, y + 5), "#f8d8ff")
    else:
        for x, y in ((84, 105), (275, 105)):
            d.polygon([(x, y - 10), (x + 9, y), (x, y + 10), (x - 9, y)],
                      fill=oro, outline="#e4d5a6")
    im.resize((720, 440), Image.Resampling.NEAREST).save(SALIDA / f"sala_{tema}.png")


def tema_de(nombre):
    texto = nombre.lower()
    if any(t in texto for t in ("jardín", "minish", "raíces", "picori", "fuente")):
        return "bosque"
    if any(t in texto for t in ("agua", "acueducto", "nubes", "cristal")):
        return "agua"
    if any(t in texto for t in ("biblioteca", "archivo", "santuario", "capilla")):
        return "biblioteca"
    return "palacio"


def generar_personalizada(nombre):
    tema = tema_de(nombre)
    base = Image.open(SALIDA / f"sala_{tema}.png").resize(
        (360, 220), Image.Resampling.NEAREST).convert("RGB")
    d = ImageDraw.Draw(base)
    semilla = int(hashlib.sha1(nombre.encode("utf-8")).hexdigest()[:8], 16)
    rng = random.Random(semilla)
    # Cada sala tiene distinta disposición y motivos en muros y pisos.
    tonos = ["#d1ae72", "#79a7a0", "#9d7abd", "#bf8763", "#85a56d"]
    color = tonos[semilla % len(tonos)]
    # El motivo central cambia por sala: el mismo grafo crea habitaciones
    # reconocibles en vez de repetir una plantilla con otra paleta.
    alfombra = ["#253d42", "#37433c", "#3d3449", "#453b37", "#294452"][semilla % 5]
    rect(d, (129, 65, 231, 155), alfombra)
    d.rectangle((133, 69, 227, 151), outline=color, width=2)
    simbolo = semilla % 4
    if simbolo == 0:
        for radio in (34, 23, 11):
            d.ellipse((180-radio, 110-radio, 180+radio, 110+radio),
                      outline=color, width=2)
        d.line((143, 110, 217, 110), fill=color, width=2)
    elif simbolo == 1:
        d.polygon([(180, 73), (218, 110), (180, 147), (142, 110)],
                  outline=color, fill=alfombra)
        d.polygon([(180, 86), (204, 110), (180, 134), (156, 110)],
                  fill=color)
    elif simbolo == 2:
        d.polygon([(180, 77), (214, 133), (146, 133)],
                  outline=color, fill=alfombra)
        d.polygon([(180, 91), (204, 125), (156, 125)], fill=color)
        d.line((150, 140, 210, 140), fill=color, width=3)
    else:
        rect(d, (173, 78, 187, 142), color)
        rect(d, (148, 103, 212, 117), color)
        rect(d, (177, 82, 183, 138), alfombra)
        rect(d, (152, 107, 208, 113), alfombra)
    for x in (68, 291):
        for y in (67, 137):
            tipo = rng.randrange(4)
            if tipo == 0:  # Vasija
                d.ellipse((x - 10, y - 8, x + 10, y + 10), fill="#b57853",
                          outline="#f0bb7b", width=2)
                rect(d, (x - 7, y - 12, x + 7, y - 7), "#e7ad70")
            elif tipo == 1:  # Losa grabada
                rect(d, (x - 10, y - 10, x + 10, y + 10), "#182d37")
                d.polygon([(x, y - 7), (x + 7, y), (x, y + 7), (x - 7, y)],
                          fill=color)
            elif tipo == 2:  # Arca decorativa
                rect(d, (x - 11, y - 8, x + 11, y + 9), "#745846")
                rect(d, (x - 8, y - 7, x + 8, y - 4), "#c7a67a")
                rect(d, (x - 2, y - 2, x + 2, y + 7), color)
            else:  # Hojas / cristales
                for dx, dy in ((-7, 0), (7, 2), (0, -7)):
                    d.polygon([(x + dx, y + dy - 6), (x + dx + 5, y + dy),
                               (x + dx, y + dy + 6), (x + dx - 5, y + dy)],
                              fill=color)
    # Estandarte único; el centro queda libre para Link y el combate.
    rect(d, (160, 21, 200, 31), "#1b2d38")
    rect(d, (163, 22, 197, 29), color)
    for i in range(5):
        if semilla & (1 << i):
            rect(d, (168 + i * 5, 24, 171 + i * 5, 27), "#273a42")
    clave = hashlib.sha1(nombre.encode("utf-8")).hexdigest()[:10]
    base.resize((720, 440), Image.Resampling.NEAREST).save(
        SALIDA / f"habitacion_{clave}.png")


# Paleta y patrones dibujados pixel a pixel. Son sprites originales.
C = {
    ".": None, "o": "#222f37", "g": "#376b46", "G": "#5a9c54",
    "L": "#a7ca72", "y": "#e7cd78", "f": "#f2bf8d", "h": "#9d673b",
    "b": "#4075a1", "B": "#79a9cc", "s": "#b9bdba", "w": "#f5e5b0",
    "r": "#ba5455", "p": "#734f93",
}

HEROE = [
    "................",
    "......g.........",
    ".....ggg........",
    "....gGGGg.......",
    "...ggGGGGg......",
    "..ggGGGGGg......",
    "...yGGLyy......",
    "...yffffy......",
    "...hfoffh......",
    "....fyyf.......",
    "...oGGGGo......",
    "..osGGGGso.....",
    "..sGGoGGGs.....",
    "...oGGGGo......",
    "...ogGGgo......",
    "....oGGo.......",
    "....obbo.......",
    "...obbBbo......",
    "...oohhoo......",
    "................",
]


def sprite(nombre, patron, escala=3, cambiar=None):
    paleta = dict(C)
    if cambiar:
        paleta.update(cambiar)
    ancho = max(len(fila) for fila in patron)
    imagen = Image.new("RGBA", (ancho, len(patron)), (0, 0, 0, 0))
    d = ImageDraw.Draw(imagen)
    for y, fila in enumerate(patron):
        for x, c in enumerate(fila):
            if paleta[c]:
                d.point((x, y), fill=paleta[c])
    imagen.resize((ancho * escala, len(patron) * escala),
                  Image.Resampling.NEAREST).save(SALIDA / f"{nombre}.png")


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    for tema, colores in PALETAS.items():
        generar_sala(tema, colores)
    sys.path.insert(0, str(SALIDA.parent))
    import mazmorra
    for nombre in [mazmorra.SALA_INICIAL, *mazmorra.NOMBRES_SALAS]:
        generar_personalizada(nombre)
    sprite("link_abajo_0", HEROE)
    sprite("link_abajo_1", HEROE, cambiar={"b": "#568bb4", "B": "#5488af"})
    sprite("link_arriba_0", HEROE, cambiar={"f": "#67894d", "h": "#4a703e"})
    sprite("link_arriba_1", HEROE, cambiar={"f": "#769953", "h": "#4a703e",
                                           "b": "#568bb4"})
    sprite("link_izquierda_0", HEROE)
    sprite("link_izquierda_1", HEROE, cambiar={"b": "#568bb4"})
    # Los ojos y el escudo cambian de lado al girar.
    for paso in (0, 1):
        imagen = Image.open(SALIDA / f"link_izquierda_{paso}.png")
        imagen.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(
            SALIDA / f"link_derecha_{paso}.png")
    sprite("cofre", [
        "................", "..oooooooooooo..", ".oyyyyyyyyyyyyo.",
        ".oyywwwwwwwyyyo.", ".oooooooooooooo.", ".ohhhhhhhhhhhho.",
        ".ohhhhhyyhhhho.", ".ohhhhhyyhhhho.", ".ohhhhhyyhhhho.",
        ".oooooooooooooo.", "................",
    ], escala=3)
    sprite("vaati", [
        "................", ".....pppp.......", "...pppppppp.....",
        "..ppprrrrppp....", "..ppfwwwfppp....", "...pfooffpp.....",
        "...ppffffpp.....", "..pppppppppp....", ".pppppppppppp...",
        ".ppppprrppppp...", "..ppprrrrppp....", "...pppppppp.....",
        "...ooppppoo.....", "..oo......oo....", "................",
    ], escala=4)


if __name__ == "__main__":
    main()
