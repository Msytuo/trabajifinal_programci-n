import random
from  PIL import Image, ImageDraw, ImageFont, ImageTk

# Valores de la baraja española (sin 8 ni 9)
VALORES_CARTA = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
PALOS = ["Oros", "Copas", "Espadas", "Bastos"]
NOMBRES_FIGURAS = {1: "As", 10: "Sota", 11: "Caballo", 12: "Rey"}


def crear_baraja():
    """Crea una baraja española de 40 cartas y la mezcla aleatoriamente."""
    baraja = [{"valor": valor, "palo": palo} for palo in PALOS for valor in VALORES_CARTA]
    random.shuffle(baraja)
    return baraja


def formatear_carta(carta):
    """Devuelve una representación legible de la carta, por ejemplo: 'Rey de Oros'."""
    nombre = NOMBRES_FIGURAS.get(carta["valor"], str(carta["valor"]))
    return f"{nombre} de {carta['palo']}"


def repartir_cartas(baraja, descartes, manos):
    """
    Reparte cartas hasta que cada uno de los 4 jugadores tenga 4 cartas en la mano.
    Si se acaba el mazo principal durante los descartes, baraja los descartes.
    """
    for jugador in manos:
        while len(manos[jugador]) < 4:
            if not baraja:
                baraja.extend(descartes)
                descartes.clear()
                random.shuffle(baraja)
            manos[jugador].append(baraja.pop())


def valor_mus(carta, ocho_reyes=True):
    """
    Convierte el valor real de la carta a su valor equivalente en el Mus.
    A 8 reyes: el 3 cuenta como Rey (12) y el 2 cuenta como As (1).
    """
    val = carta["valor"]
    if ocho_reyes:
        if val == 3:
            return 12
        if val == 2:
            return 1
    return val


def evaluar_grande(mano, ocho_reyes=True):
    """
    Devuelve una tupla con los valores ordenados de mayor a menor.
    En Python, comparar dos tuplas (ej. (12, 12, 7, 1) > (12, 11, 10, 10))
    resuelve automáticamente quién gana a Grande.
    """
    valores = [valor_mus(c, ocho_reyes) for c in mano]
    return tuple(sorted(valores, reverse=True))


def evaluar_chica(mano, ocho_reyes=True):
    """
    Devuelve los valores ordenados de menor a mayor.
    NOTA: A Chica gana la tupla MENOR (ej. (1, 1, 4, 5) < (1, 4, 6, 12)).
    """
    valores = [valor_mus(c, ocho_reyes) for c in mano]
    return tuple(sorted(valores))


def evaluar_pares(mano, ocho_reyes=True):
    """
    Evalúa si la mano tiene Pares y devuelve:
    (tipo_jugada, desempate, piedras_extra, nombre_jugada)
    - tipo_jugada: 0 (Nada), 1 (Pareja), 2 (Medias), 3 (Duples)
    """
    valores = [valor_mus(c, ocho_reyes) for c in mano]
    conteo = {}
    for v in valores:
        conteo[v] = conteo.get(v, 0) + 1

    # Ordenamos por frecuencia (más repetidas primero) y luego por valor de carta
    repeticiones = sorted(conteo.items(), key=lambda x: (x[1], x[0]), reverse=True)

    # Caso 1: 4 cartas iguales -> Duples (3 piedras)
    if repeticiones[0][1] == 4:
        val = repeticiones[0][0]
        return (3, (val, val), 3, "Duples")

    # Caso 2: Dos parejas distintas -> Duples (3 piedras)
    if len(repeticiones) == 2 and repeticiones[0][1] == 2 and repeticiones[1][1] == 2:
        val_mayor = repeticiones[0][0]
        val_menor = repeticiones[1][0]
        return (3, (val_mayor, val_menor), 3, "Duples")

    # Caso 3: Trío -> Medias (2 piedras)
    if repeticiones[0][1] == 3:
        val = repeticiones[0][0]
        return (2, (val,), 2, "Medias")

    # Caso 4: Una pareja -> Pareja (1 piedra)
    if repeticiones[0][1] == 2:
        val = repeticiones[0][0]
        return (1, (val,), 1, "Pareja")

    return (0, (), 0, "Sin pares")


def evaluar_juego(mano, ocho_reyes=True):
    """
    Calcula los puntos para Juego (31 o más) o Punto (30 o menos).
    Devuelve: (tiene_juego, fuerza_jerarquia, suma_puntos, piedras_extra)
    """
    suma = 0
    for c in mano:
        val = valor_mus(c, ocho_reyes)
        if val >= 10:  # Sota, Caballo, Rey (y el 3 si es 8 reyes) valen 10 puntos
            suma += 10

        elif val == 2:
            suma += 1
        else:
            suma += val

    if suma >= 31:
        # En el Mus, el 31 es el mejor juego (3 piedras), luego el 32 (2 piedras),
        # y después orden descendente: 40, 37, 36, 35, 34, 33 (2 piedras)
        if suma == 31:
            return (True, 100, suma, 3)
        elif suma == 32:
            return (True, 99, suma, 2)
        else:
            return (True, suma, suma, 2)
    else:
        # Si nadie tiene juego, se juega al Punto: gana el que más se acerque a 30 (1 piedra)
        return (False, suma, suma, 1)


# Bloque de prueba para comprobar que las reglas del Mus funcionan bien
if __name__ == "__main__":
    mazo = crear_baraja()
    manos_prueba = {"Jugador 1": [], "Bot 1": [], "Jugador 2": [], "Bot 2": []}
    descartes = []
    repartir_cartas(mazo, descartes, manos_prueba)

    for jugador, mano in manos_prueba.items():
        cartas_texto = [formatear_carta(c) for c in mano]
        pares = evaluar_pares(mano)
        juego = evaluar_juego(mano)
        print(f"\n{jugador}: {', '.join(cartas_texto)}")
        print(f"  -> Grande: {evaluar_grande(mano)} | Chica: {evaluar_chica(mano)}")
        print(f"  -> Pares: {pares[3]} (Fuerza: {pares[0]}, Desempate: {pares[1]})")
        print(f"  -> {'JUEGO' if juego[0] else 'PUNTO'}: {juego[2]} puntos")


# Caché para que Python no borre las imágenes de la memoria al mostrarlas en Tkinter
_CACHE_IMAGENES_CARTAS = {}


def obtener_imagen_carta(carta, seleccionada=False, ancho=115, alto=170):
    """
    Genera y devuelve una imagen Tkinter (ImageTk.PhotoImage) ilustrada
    de la carta española indicada.
    """
    clave = (carta["valor"], carta["palo"], seleccionada, ancho, alto)
    if clave in _CACHE_IMAGENES_CARTAS:
        return _CACHE_IMAGENES_CARTAS[clave]

    # Fondo marfil (o amarillo suave si está seleccionada para descartar)
    color_fondo = "#fff3b0" if seleccionada else "#fcfaf2"
    color_borde = "#e67e22" if seleccionada else "#2c3e50"
    grosor_borde = 4 if seleccionada else 2

    img = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rectángulo redondeado de la carta
    draw.rounded_rectangle(
        [2, 2, ancho - 3, alto - 3],
        radius=12, fill=color_fondo, outline=color_borde, width=grosor_borde
    )

    # Marco interior estilo naipe español (pinta continua o discontinua según palo)
    colores_palo = {
        "Oros": "#d4a017",
        "Copas": "#c0392b",
        "Espadas": "#2980b9",
        "Bastos": "#27ae60"
    }
    color_palo = colores_palo[carta["palo"]]
    draw.rounded_rectangle(
        [9, 9, ancho - 10, alto - 10],
        radius=7, outline=color_palo, width=2
    )

    # Fuente para números y letras
    try:
        fuente_num = ImageFont.truetype("arialbd.ttf", 18)
        fuente_fig = ImageFont.truetype("arialbd.ttf", 13)
    except IOError:
        fuente_num = ImageFont.load_default()
        fuente_fig = ImageFont.load_default()

    # Etiqueta superior izquierda e inferior derecha
    etiquetas = {1: "1", 10: "10", 11: "11", 12: "12"}
    texto_esquina = etiquetas.get(carta["valor"], str(carta["valor"]))
    draw.text((14, 12), texto_esquina, fill=color_palo, font=fuente_num)
    draw.text((ancho - 30, alto - 32), texto_esquina, fill=color_palo, font=fuente_num)

    # Dibujo central del palo o figura
    cx, cy = ancho // 2, alto // 2
    palo = carta["palo"]

    if palo == "Oros":
        # Moneda dorada con detalles
        draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill="#f1c40f", outline="#b7950b", width=3)
        draw.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], outline="#9a7d0a", width=2)
        draw.polygon([(cx, cy - 10), (cx + 10, cy), (cx, cy + 10), (cx - 10, cy)], fill="#b7950b")

    elif palo == "Copas":
        # Cáliz rojo y dorado
        draw.pieslice([cx - 22, cy - 28, cx + 22, cy + 8], start=0, end=180, fill="#c0392b", outline="#78281f", width=2)
        draw.rectangle([cx - 4, cy + 6, cx + 4, cy + 24], fill="#d4a017", outline="#78281f", width=1)
        draw.polygon([(cx - 18, cy + 28), (cx + 18, cy + 28), (cx + 10, cy + 22), (cx - 10, cy + 22)], fill="#d4a017", outline="#78281f")

    elif palo == "Espadas":
        # Espada azul con empuñadura dorada
        draw.polygon([(cx, cy - 34), (cx + 7, cy - 20), (cx + 5, cy + 14), (cx - 5, cy + 14), (cx - 7, cy - 20)], fill="#5dade2", outline="#1b4f72")
        draw.line([(cx, cy - 30), (cx, cy + 14)], fill="#ebf5fb", width=2)
        draw.rectangle([cx - 18, cy + 14, cx + 18, cy + 19], fill="#d4a017", outline="#7e5109")
        draw.rectangle([cx - 4, cy + 19, cx + 4, cy + 31], fill="#922b21")
        draw.ellipse([cx - 6, cy + 29, cx + 6, cy + 36], fill="#d4a017")

    elif palo == "Bastos":
        # Garrote verde/marrón con nudos
        draw.polygon([(cx - 9, cy - 30), (cx + 9, cy - 30), (cx + 6, cy + 30), (cx - 6, cy + 30)], fill="#27ae60", outline="#145a32")
        for ny in (-16, 0, 16):
            draw.ellipse([cx - 11, cy + ny - 3, cx + 11, cy + ny + 3], fill="#1e8449", outline="#145a32")

    # Si es figura (Sota, Caballo, Rey), añadimos un distintivo en la parte inferior
    nombres_fig = {10: "SOTA", 11: "CABALLO", 12: "REY"}
    if carta["valor"] in nombres_fig:
        draw.rectangle([16, alto - 52, ancho - 16, alto - 34], fill=color_palo)
        draw.text((22, alto - 50), nombres_fig[carta["valor"]], fill="white", font=fuente_fig)

    foto_tk = ImageTk.PhotoImage(img)
    _CACHE_IMAGENES_CARTAS[clave] = foto_tk
    return foto_tk