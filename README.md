# Proyecto Mus

Este es nuestro proyecto de python, es un simulador del "mus" (el juego de cartas). Juegas tu con un compañero contra 2 rivales, los 3 son bots. Gana la pareja que llegue antes a 40 piedras.

## Que hace falta

- Python 3
- Pillow (es para dibujar las cartas: espadas, oros, copas y bastos)

```
python -m pip install pillow
```

## Como se ejecuta

```
python main.py
```

Hay que ejecutarlo desde la carpeta del proyecto porque si no no encuentra la partida guardada ni el historial.

## Como se juega

Al empezar eliges si quieres jugar con 8 reyes o con 4 reyes y pones tu nombre.

Primero va el mus. En la version de ventanas pinchas en las cartas que quieres tirar (se ponen amarillas) y le das a MUS, o le das a CORTAR. En la de consola pones m o c y luego los numeros de las cartas.

Despues van los lances: grande, chica, pares y juego (o punto si nadie tiene juego). Puedes pasar, envidar u órdago. Al final de la mano se cuentan las piedras.

Si no sabes jugar al mus pregúntale como jugar a Marcos que te lo explica mejor.

## Archivos

- `main.py` -> el juego por consola
- `interfaz.py` -> el juego con ventanas (tkinter)
- `baraja.py` -> las cartas, repartir, ver quien gana y los dibujos
- `datos.py` -> guardar, cargar y el historial
- `partida_mus.json` -> la partida guardada
- `historial_mus.csv` -> las partidas que se han terminado

## Cosas que faltan o se podrian mejorar

- Los bots son bastante simples, no van de farol ni nada
- No esta añadido el concepto de prioridad de victoria en caso de empates entre los jugadores 2 y 3
- El sistema de apuestas es muy simple no hay forma de apostar 3 piedras son apuestas muy lineales
- Se podría añadir un sistema de señas con las señas prestablecidas en el mus, también faltan excepciones como las manos conocidas como "La Real" y "El Perete". 
