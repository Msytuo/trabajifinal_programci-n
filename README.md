# Proyecto Mus

Este es mi proyecto de python, es un simulador del mus (el juego de cartas). Juegas tu con un compañero contra 2 rivales, los 3 son bots. Gana la pareja que llegue antes a 40 piedras.

## Que hace falta

- Python 3
- Pillow (es para dibujar las cartas)

```
pip install pillow
```

## Como se ejecuta

Hay dos versiones. La de ventanas:

```
python interfaz.py
```

y la de consola, que fue la que hice primero y luego ya hice la otra:

```
python main.py
```

Hay que ejecutarlo desde la carpeta del proyecto porque si no no encuentra la partida guardada ni el historial.

## Como se juega

Al empezar eliges si quieres jugar con 8 reyes o con 4 reyes y pones tu nombre.

Primero va el mus. En la version de ventanas pinchas en las cartas que quieres tirar (se ponen amarillas) y le das a MUS, o le das a CORTAR. En la de consola pones m o c y luego los numeros de las cartas.

Despues van los lances: grande, chica, pares y juego (o punto si nadie tiene juego). Puedes pasar, envidar u órdago. Al final de la mano se cuentan las piedras.

Si no sabes jugar al mus pues esto no te lo voy a explicar entero porque es muy largo.

## Archivos

- `main.py` -> el juego por consola
- `interfaz.py` -> el juego con ventanas (tkinter)
- `baraja.py` -> las cartas, repartir, ver quien gana y los dibujos
- `datos.py` -> guardar, cargar y el historial
- `partida_mus.json` -> la partida guardada
- `historial_mus.csv` -> las partidas que se han terminado

## Cosas que faltan o se podrian mejorar

- Los bots son bastante simples, no van de farol ni nada
- Las dos versiones no funcionan exactamente igual (la de ventanas esta mas completa)
- Hay codigo repetido entre main.py y interfaz.py
- Las cartas se podrian ver mas bonitas
