import random
import baraja

JUGADORES = ["Tú", "Rival 1", "Compañero", "Rival 2"]


def orden_jugadores_mano(estado):
    """Devuelve los 4 jugadores empezando por quien es 'Mano' en esta ronda."""
    idx = estado.get("indice_mano", 0) % 4
    return JUGADORES[idx:] + JUGADORES[:idx]


def es_mano_pareja1(estado):
    """Devuelve True si 'Tu Pareja' va por delante en el orden de mano."""
    return orden_jugadores_mano(estado)[0] in ("Tú", "Compañero")


def jugador_puede_hablar(manos, jugador, lance, ocho_reyes):
    """En Pares y Juego solo hablan quienes realmente llevan pares o juego."""
    if lance == "Pares":
        return baraja.evaluar_pares(manos[jugador], ocho_reyes)[0] > 0
    elif lance == "Juego":
        return baraja.evaluar_juego(manos[jugador], ocho_reyes)[0]
    return True


def evaluar_fuerza_bot(lance, mano, ocho_reyes):
    """Determina si un bot tiene cartas suficientes para envidar o aceptar."""
    if lance == "Grande":
        return baraja.evaluar_grande(mano, ocho_reyes)[0] >= 12
    elif lance == "Chica":
        return baraja.evaluar_chica(mano, ocho_reyes)[0] == 1
    elif lance == "Pares":
        return baraja.evaluar_pares(mano, ocho_reyes)[0] >= 1
    elif lance == "Juego":
        return baraja.evaluar_juego(mano, ocho_reyes)[2] in (31, 32, 40, 39, 38)
    elif lance == "Punto":
        return baraja.evaluar_juego(mano, ocho_reyes)[2] >= 28
    return False


def descartar_bots(mazo, descartes, manos, ocho_reyes):
    """Ejecuta los descartes de los 3 bots y reparte cartas nuevas a todos."""
    for bot in ["Rival 1", "Compañero", "Rival 2"]:
        nuevas = [c for c in manos[bot] if not (4 <= baraja.valor_mus(c, ocho_reyes) <= 7)]
        for c in manos[bot]:
            if 4 <= baraja.valor_mus(c, ocho_reyes) <= 7:
                descartes.append(c)
        if len(nuevas) == 4:
            descartes.append(nuevas.pop(0))
        manos[bot] = nuevas
    baraja.repartir_cartas(mazo, descartes, manos)


def calcular_conteo_mano(manos, apuestas, estado):
    """
    Calcula los ganadores de cada lance, suma las piedras al marcador,
    rota la mano y devuelve la lista de líneas para el resumen visual.
    """
    ocho = estado["ocho_reyes"]
    marc = estado["marcador"]
    p1_es_mano = es_mano_pareja1(estado)
    lineas = [f"(Mano en esta ronda: {orden_jugadores_mano(estado)[0]})"]

    for j in JUGADORES:
        cartas_txt = ", ".join(baraja.formatear_carta(c) for c in manos[j])
        lineas.append(f"{j}: {cartas_txt}")
    lineas.append("-" * 50)

    # 1. Grande
    if apuestas["Grande"] > 0:
        g_p1 = max(baraja.evaluar_grande(manos["Tú"], ocho), baraja.evaluar_grande(manos["Compañero"], ocho))
        g_p2 = max(baraja.evaluar_grande(manos["Rival 1"], ocho), baraja.evaluar_grande(manos["Rival 2"], ocho))
        gana_p1 = (g_p1 > g_p2) or (g_p1 == g_p2 and p1_es_mano)
        ganador = "Tu Pareja" if gana_p1 else "Pareja Rival"
        marc[ganador] += apuestas["Grande"]
        lineas.append(f"• Grande: +{apuestas['Grande']} piedras para {ganador}")
    else:
        lineas.append("• Grande: Resuelto por deje durante las apuestas")

    # 2. Chica
    if apuestas["Chica"] > 0:
        c_p1 = min(baraja.evaluar_chica(manos["Tú"], ocho), baraja.evaluar_chica(manos["Compañero"], ocho))
        c_p2 = min(baraja.evaluar_chica(manos["Rival 1"], ocho), baraja.evaluar_chica(manos["Rival 2"], ocho))
        gana_p1 = (c_p1 < c_p2) or (c_p1 == c_p2 and p1_es_mano)
        ganador = "Tu Pareja" if gana_p1 else "Pareja Rival"
        marc[ganador] += apuestas["Chica"]
        lineas.append(f"• Chica: +{apuestas['Chica']} piedras para {ganador}")
    else:
        lineas.append("• Chica: Resuelto por deje durante las apuestas")

    # 3. Pares
    pares_j = {j: baraja.evaluar_pares(manos[j], ocho) for j in JUGADORES}
    p1_pares = pares_j["Tú"][0] > 0 or pares_j["Compañero"][0] > 0
    p2_pares = pares_j["Rival 1"][0] > 0 or pares_j["Rival 2"][0] > 0

    if p1_pares and p2_pares:
        mejor_p1 = max(pares_j["Tú"][:2], pares_j["Compañero"][:2])
        mejor_p2 = max(pares_j["Rival 1"][:2], pares_j["Rival 2"][:2])
        gana_p1 = (mejor_p1 > mejor_p2) or (mejor_p1 == mejor_p2 and p1_es_mano)
        apuesta_p = apuestas["Pares"]
        if gana_p1:
            extra = pares_j["Tú"][2] + pares_j["Compañero"][2]
            total = apuesta_p + extra
            marc["Tu Pareja"] += total
            detalle = f"{apuesta_p} apuesta + {extra} jugada" if apuesta_p > 0 else f"deje ya sumado + {extra} jugada"
            lineas.append(f"• Pares: +{total} piedras para Tu Pareja ({detalle})")
        else:
            extra = pares_j["Rival 1"][2] + pares_j["Rival 2"][2]
            total = apuesta_p + extra
            marc["Pareja Rival"] += total
            detalle = f"{apuesta_p} apuesta + {extra} jugada" if apuesta_p > 0 else f"deje ya sumado + {extra} jugada"
            lineas.append(f"• Pares: +{total} piedras para Pareja Rival ({detalle})")
    elif p1_pares and not p2_pares:
        extra = pares_j["Tú"][2] + pares_j["Compañero"][2]
        marc["Tu Pareja"] += extra
        lineas.append(f"• Pares: Solo vosotros tenéis pares (+{extra} piedras)")
    elif p2_pares and not p1_pares:
        extra = pares_j["Rival 1"][2] + pares_j["Rival 2"][2]
        marc["Pareja Rival"] += extra
        lineas.append(f"• Pares: Solo los rivales tienen pares (+{extra} piedras)")
    else:
        lineas.append("• Pares: Nadie tiene pares (0 piedras)")

    # 4. Juego / Punto
    juego_j = {j: baraja.evaluar_juego(manos[j], ocho) for j in JUGADORES}
    p1_juego = juego_j["Tú"][0] or juego_j["Compañero"][0]
    p2_juego = juego_j["Rival 1"][0] or juego_j["Rival 2"][0]

    if p1_juego and p2_juego:
        mejor_p1 = max(juego_j["Tú"][1], juego_j["Compañero"][1])
        mejor_p2 = max(juego_j["Rival 1"][1], juego_j["Rival 2"][1])
        gana_p1 = (mejor_p1 > mejor_p2) or (mejor_p1 == mejor_p2 and p1_es_mano)
        apuesta_j = apuestas["Juego"]
        if gana_p1:
            extra = (juego_j["Tú"][3] if juego_j["Tú"][0] else 0) + (juego_j["Compañero"][3] if juego_j["Compañero"][0] else 0)
            total = apuesta_j + extra
            marc["Tu Pareja"] += total
            detalle = f"{apuesta_j} apuesta + {extra} jugada" if apuesta_j > 0 else f"deje ya sumado + {extra} jugada"
            lineas.append(f"• Juego: +{total} piedras para Tu Pareja ({detalle})")
        else:
            extra = (juego_j["Rival 1"][3] if juego_j["Rival 1"][0] else 0) + (juego_j["Rival 2"][3] if juego_j["Rival 2"][0] else 0)
            total = apuesta_j + extra
            marc["Pareja Rival"] += total
            detalle = f"{apuesta_j} apuesta + {extra} jugada" if apuesta_j > 0 else f"deje ya sumado + {extra} jugada"
            lineas.append(f"• Juego: +{total} piedras para Pareja Rival ({detalle})")
    elif p1_juego and not p2_juego:
        extra = (juego_j["Tú"][3] if juego_j["Tú"][0] else 0) + (juego_j["Compañero"][3] if juego_j["Compañero"][0] else 0)
        marc["Tu Pareja"] += extra
        lineas.append(f"• Juego: Solo vosotros tenéis juego (+{extra} piedras)")
    elif p2_juego and not p1_juego:
        extra = (juego_j["Rival 1"][3] if juego_j["Rival 1"][0] else 0) + (juego_j["Rival 2"][3] if juego_j["Rival 2"][0] else 0)
        marc["Pareja Rival"] += extra
        lineas.append(f"• Juego: Solo los rivales tienen juego (+{extra} piedras)")
    else:
        apuesta_pt = apuestas["Punto"]
        if apuesta_pt > 0:
            mejor_p1 = max(juego_j["Tú"][1], juego_j["Compañero"][1])
            mejor_p2 = max(juego_j["Rival 1"][1], juego_j["Rival 2"][1])
            gana_p1 = (mejor_p1 > mejor_p2) or (mejor_p1 == mejor_p2 and p1_es_mano)
            ganador = "Tu Pareja" if gana_p1 else "Pareja Rival"
            total = apuesta_pt + 1
            marc[ganador] += total
            lineas.append(f"• Punto: +{total} piedras para {ganador} ({apuesta_pt} apuesta + 1 punto)")
        else:
            lineas.append("• Punto: Resuelto por deje durante las apuestas")

    estado["indice_mano"] = (estado.get("indice_mano", 0) + 1) % 4
    return lineas