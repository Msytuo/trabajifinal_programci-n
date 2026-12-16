import json
import csv
import os
from datetime import datetime

ARCHIVO_JSON = "partidas_guardadas.json"
ARCHIVO_CSV = "historial_mus.csv"


def obtener_todas_las_partidas():
    """Devuelve un diccionario con todas las partidas guardadas {id: datos_partida}."""
    if not os.path.exists(ARCHIVO_JSON):
        return {}
    try:
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
            datos = json.load(f)
            return datos if isinstance(datos, dict) else {}
    except (json.JSONDecodeError, IOError):
        return {}


def guardar_partida(estado_partida):
    """Guarda o actualiza la partida actual dentro del archivo JSON sin borrar las demás."""
    partidas = obtener_todas_las_partidas()

    # Si la partida es nueva, le asignamos un ID único basado en la hora exacta
    if "id_partida" not in estado_partida:
        estado_partida["id_partida"] = datetime.now().strftime("%Y%m%d_%H%M%S")

    estado_partida["fecha_guardado"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    partidas[estado_partida["id_partida"]] = estado_partida

    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(partidas, f, indent=4, ensure_ascii=False)


def eliminar_partida(id_partida):
    """Elimina una partida concreta (útil cuando termina o si el usuario la borra)."""
    partidas = obtener_todas_las_partidas()
    if id_partida in partidas:
        del partidas[id_partida]
        with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
            json.dump(partidas, f, indent=4, ensure_ascii=False)


def registrar_historial_csv(jugador, ganador, puntos_p1, puntos_p2):
    """Añade una línea al historial de partidas terminadas en CSV."""
    existe = os.path.exists(ARCHIVO_CSV)
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    with open(ARCHIVO_CSV, "a", newline="", encoding="utf-8-sig") as f:
        escritor = csv.writer(f, delimiter=";")
        if not existe:
            escritor.writerow(["Fecha", "Jugador", "Ganador", "Tu Pareja", "Pareja Rival"])
        escritor.writerow([fecha, jugador, ganador, puntos_p1, puntos_p2])