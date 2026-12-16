import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import os
import baraja
import datos
import logica_juego as lj


class AppMus:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Mus - Proyecto Python")
        self.root.geometry("850x640")
        self.root.configure(bg="#1e5631")

        self.estado_partida = None
        self.mazo = []
        self.descartes = []
        self.manos = {}
        self.cartas_seleccionadas = set()

        self.lances_pendientes = []
        self.lance_actual = ""
        self.apuestas = {}
        self.apuesta_en_curso = 0

        self.mostrar_menu_principal()

    def limpiar_ventana(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ================= PANTALLA 1: MENÚ PRINCIPAL =================
    def mostrar_menu_principal(self):
        self.limpiar_ventana()

        tk.Label(
            self.root, text="SIMULADOR DE MUS", font=("Arial", 28, "bold"),
            bg="#1e5631", fg="#ffd700"
        ).pack(pady=40)

        estilo_boton = {
            "font": ("Arial", 13, "bold"), "width": 28, "pady": 10,
            "bg": "#f4f4f4", "cursor": "hand2"
        }

        tk.Button(self.root, text="Nueva Partida (8 Reyes)", command=lambda: self.iniciar_nueva(True), **estilo_boton).pack(pady=8)
        tk.Button(self.root, text="Nueva Partida (4 Reyes)", command=lambda: self.iniciar_nueva(False), **estilo_boton).pack(pady=8)
        tk.Button(self.root, text="Cargar Partida Guardada", command=self.cargar_partida, **estilo_boton).pack(pady=8)
        tk.Button(self.root, text="Ver Historial de Partidas", command=self.ver_historial, **estilo_boton).pack(pady=8)
        tk.Button(
            self.root, text="Salir", command=self.root.quit,
            font=("Arial", 12), width=15, pady=6, bg="#d9534f", fg="white", cursor="hand2"
        ).pack(pady=25)

    def iniciar_nueva(self, ocho_reyes):
        nombre = simpledialog.askstring("Nombre", "Introduce tu nombre de jugador:", parent=self.root)
        if not nombre:
            nombre = "Jugador"
        self.estado_partida = {
            "jugador": nombre,
            "ocho_reyes": ocho_reyes,
            "indice_mano": 0,
            "marcador": {"Tu Pareja": 0, "Pareja Rival": 0}
        }
        self.empezar_mano()

    def cargar_partida(self):
        partidas = datos.obtener_todas_las_partidas()
        if not partidas:
            messagebox.showwarning("Aviso", "No hay ninguna partida guardada.")
            return

        ventana_cargar = tk.Toplevel(self.root)
        ventana_cargar.title("Partidas Guardadas")
        ventana_cargar.geometry("560x380")
        ventana_cargar.configure(bg="#1e5631")
        ventana_cargar.grab_set()  # Bloquea la ventana principal hasta elegir

        tk.Label(
            ventana_cargar, text="Selecciona una partida para continuar:",
            font=("Arial", 14, "bold"), bg="#1e5631", fg="#ffd700"
        ).pack(pady=12)

        lista_box = tk.Listbox(ventana_cargar, font=("Arial", 11), width=62, height=11)
        lista_box.pack(pady=8, padx=15)

        ids_ordenados = list(partidas.keys())
        for pid in ids_ordenados:
            p = partidas[pid]
            modo = "8 Reyes" if p.get("ocho_reyes", True) else "4 Reyes"
            marc = p["marcador"]
            fecha = p.get("fecha_guardado", "Sin fecha")
            texto = f"{p['jugador']} ({modo})  |  Marcador: {marc['Tu Pareja']}-{marc['Pareja Rival']}  |  {fecha}"
            lista_box.insert(tk.END, texto)

        def confirmar_carga():
            seleccion = lista_box.curselection()
            if not seleccion:
                messagebox.showwarning("Aviso", "Selecciona una partida de la lista.", parent=ventana_cargar)
                return
            id_elegido = ids_ordenados[seleccion[0]]
            cargada = partidas[id_elegido]
            cargada.setdefault("indice_mano", 0)
            self.estado_partida = cargada
            ventana_cargar.destroy()
            self.empezar_mano()

        def borrar_seleccionada():
            seleccion = lista_box.curselection()
            if not seleccion:
                return
            id_elegido = ids_ordenados[seleccion[0]]
            datos.eliminar_partida(id_elegido)
            ventana_cargar.destroy()
            self.cargar_partida()

        frame_btns = tk.Frame(ventana_cargar, bg="#1e5631")
        frame_btns.pack(pady=10)

        tk.Button(
            frame_btns, text="Cargar Partida", command=confirmar_carga,
            bg="#2ecc71", font=("Arial", 11, "bold"), width=16, pady=6, cursor="hand2"
        ).grid(row=0, column=0, padx=8)

        tk.Button(
            frame_btns, text="Eliminar", command=borrar_seleccionada,
            bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), width=12, pady=6, cursor="hand2"
        ).grid(row=0, column=1, padx=8)

        tk.Button(
            frame_btns, text="Cancelar", command=ventana_cargar.destroy,
            bg="#95a5a6", fg="white", font=("Arial", 11, "bold"), width=12, pady=6, cursor="hand2"
        ).grid(row=0, column=2, padx=8)

    def ver_historial(self):
        if not os.path.exists("historial_mus.csv"):
            messagebox.showinfo("Historial", "Aún no hay partidas registradas.")
            return
        with open("historial_mus.csv", "r", encoding="utf-8-sig") as f:
            contenido = f.read().replace(";", "  |  ")
        messagebox.showinfo("Historial de Partidas", contenido)

    # ================= PANTALLA 2: MESA DE JUEGO =================
    def actualizar_marcador_visual(self):
        marc = self.estado_partida["marcador"]
        mano_actual = lj.orden_jugadores_mano(self.estado_partida)[0]
        self.lbl_marcador.config(
            text=f"MARCADOR  |  Tu Pareja: {marc['Tu Pareja']}/40  -  Pareja Rival: {marc['Pareja Rival']}/40   |   MANO: {mano_actual}"
        )

    def empezar_mano(self):
        self.limpiar_ventana()
        self.mazo = baraja.crear_baraja()
        self.descartes = []
        self.manos = {j: [] for j in lj.JUGADORES}
        baraja.repartir_cartas(self.mazo, self.descartes, self.manos)
        self.cartas_seleccionadas.clear()

        self.lbl_marcador = tk.Label(
            self.root, text="", font=("Arial", 13, "bold"),
            bg="#143d22", fg="white", pady=10
        )
        self.lbl_marcador.pack(fill="x")
        self.actualizar_marcador_visual()

        self.lbl_lance = tk.Label(
            self.root, text="FASE DE MUS", font=("Arial", 16, "bold"),
            bg="#1e5631", fg="#ffd700", pady=10
        )
        self.lbl_lance.pack()

        self.lbl_estado = tk.Label(
            self.root, text="", font=("Arial", 12),
            bg="#1e5631", fg="#ffffff", wraplength=760, height=3
        )
        self.lbl_estado.pack()

        self.frame_cartas = tk.Frame(self.root, bg="#1e5631")
        self.frame_cartas.pack(pady=15)
        self.dibujar_cartas(seleccionables=True)

        self.frame_acciones = tk.Frame(self.root, bg="#1e5631")
        self.frame_acciones.pack(pady=20)

        tk.Button(
            self.root, text="Guardar y volver al menú", command=self.guardar_y_salir,
            bg="#333333", fg="white", font=("Arial", 10), cursor="hand2"
        ).pack(side="bottom", pady=15)

        self.iniciar_ronda_mus()

    def dibujar_cartas(self, seleccionables=False):
        for w in self.frame_cartas.winfo_children():
            w.destroy()

        for i, carta in enumerate(self.manos["Tú"]):
            seleccionada = i in self.cartas_seleccionadas
            imagen_carta = baraja.obtener_imagen_carta(carta, seleccionada=seleccionada)

            btn = tk.Button(
                self.frame_cartas, image=imagen_carta, bg="#1e5631",
                activebackground="#1e5631", bd=0, highlightthickness=0,
                cursor="hand2" if seleccionables else "arrow",
                command=(lambda idx=i: self.toggle_carta(idx)) if seleccionables else None
            )
            btn.image = imagen_carta
            btn.grid(row=0, column=i, padx=12)

    def toggle_carta(self, idx):
        if idx in self.cartas_seleccionadas:
            self.cartas_seleccionadas.remove(idx)
        else:
            self.cartas_seleccionadas.add(idx)
        self.dibujar_cartas(seleccionables=True)

    # ================= FASE DE MUS =================
    def iniciar_ronda_mus(self):
        ocho = self.estado_partida["ocho_reyes"]
        orden = lj.orden_jugadores_mano(self.estado_partida)
        hablaron_antes = []

        for jugador in orden:
            if jugador == "Tú":
                break
            if baraja.evaluar_pares(self.manos[jugador], ocho)[0] >= 2 or baraja.evaluar_juego(self.manos[jugador], ocho)[2] in (31, 32, 40):
                self.dibujar_cartas(seleccionables=False)
                self.preparar_lances(f"¡{jugador} (antes de mano) dice: NO HAY MUS!")
                return
            hablaron_antes.append(f"{jugador}: Mus")

        previo = f"({', '.join(hablaron_antes)})\n" if hablaron_antes else "Eres mano. "
        self.lbl_estado.config(text=f"{previo}Selecciona cartas para descartar y pulsa MUS, o pulsa CORTAR.")
        self.poner_botones_mus()

    def poner_botones_mus(self):
        for w in self.frame_acciones.winfo_children():
            w.destroy()
        tk.Button(
            self.frame_acciones, text="MUS (Descartar seleccionadas)", command=self.accion_mus,
            bg="#2ecc71", font=("Arial", 12, "bold"), padx=15, pady=8, cursor="hand2"
        ).grid(row=0, column=0, padx=10)
        tk.Button(
            self.frame_acciones, text="CORTAR MUS (No hay Mus)", command=self.accion_cortar,
            bg="#e67e22", fg="white", font=("Arial", 12, "bold"), padx=15, pady=8, cursor="hand2"
        ).grid(row=0, column=1, padx=10)

    def accion_mus(self):
        ocho = self.estado_partida["ocho_reyes"]
        orden = lj.orden_jugadores_mano(self.estado_partida)
        idx_tu = orden.index("Tú")

        for jugador in orden[idx_tu + 1:]:
            if baraja.evaluar_pares(self.manos[jugador], ocho)[0] >= 2 or baraja.evaluar_juego(self.manos[jugador], ocho)[2] in (31, 32, 40):
                self.cartas_seleccionadas.clear()
                self.dibujar_cartas(seleccionables=False)
                self.preparar_lances(f"¡{jugador} corta el Mus: NO HAY MUS!")
                return

        for idx in sorted(self.cartas_seleccionadas, reverse=True):
            self.descartes.append(self.manos["Tú"].pop(idx))
        self.cartas_seleccionadas.clear()

        lj.descartar_bots(self.mazo, self.descartes, self.manos, ocho)
        self.dibujar_cartas(seleccionables=True)
        self.iniciar_ronda_mus()

    def accion_cortar(self):
        self.cartas_seleccionadas.clear()
        self.dibujar_cartas(seleccionables=False)
        self.preparar_lances("Has cortado el Mus. ¡Empiezan los lances!")

    # ================= LANCES Y BOTONES =================
    def preparar_lances(self, mensaje_previo):
        ocho = self.estado_partida["ocho_reyes"]
        self.apuestas = {"Grande": 0, "Chica": 0, "Pares": 0, "Juego": 0, "Punto": 0}
        self.lances_pendientes = ["Grande", "Chica"]

        p1_pares = baraja.evaluar_pares(self.manos["Tú"], ocho)[0] > 0 or baraja.evaluar_pares(self.manos["Compañero"], ocho)[0] > 0
        p2_pares = baraja.evaluar_pares(self.manos["Rival 1"], ocho)[0] > 0 or baraja.evaluar_pares(self.manos["Rival 2"], ocho)[0] > 0
        if p1_pares and p2_pares:
            self.lances_pendientes.append("Pares")

        j_tu = baraja.evaluar_juego(self.manos["Tú"], ocho)
        p1_juego = j_tu[0] or baraja.evaluar_juego(self.manos["Compañero"], ocho)[0]
        p2_juego = baraja.evaluar_juego(self.manos["Rival 1"], ocho)[0] or baraja.evaluar_juego(self.manos["Rival 2"], ocho)[0]

        if p1_juego and p2_juego:
            self.lances_pendientes.append("Juego")
            aviso_juego = f"¡Ambos tenéis Juego! (Tus puntos: {j_tu[2]})"
        elif not p1_juego and not p2_juego:
            self.lances_pendientes.append("Punto")
            aviso_juego = f"Nadie tiene Juego -> Se jugará al Punto (Tus puntos: {j_tu[2]})"
        else:
            aviso_juego = f"Solo una pareja tiene Juego -> Sin apuestas de Juego (Tus puntos: {j_tu[2]})"

        self.siguiente_lance(f"{mensaje_previo} | {aviso_juego}")

    def siguiente_lance(self, prefijo=""):
        ocho = self.estado_partida["ocho_reyes"]
        marc = self.estado_partida["marcador"]
        if marc["Tu Pareja"] >= 40 or marc["Pareja Rival"] >= 40:
            self.finalizar_partida()
            return

        if not self.lances_pendientes:
            self.resolver_conteo_final()
            return

        self.lance_actual = self.lances_pendientes.pop(0)
        self.apuesta_en_curso = 0
        self.lbl_lance.config(text=f"LANCE DE {self.lance_actual.upper()}")

        orden = lj.orden_jugadores_mano(self.estado_partida)
        texto_intro = f"{prefijo}\n" if prefijo else ""

        if not lj.jugador_puede_hablar(self.manos, "Tú", self.lance_actual, ocho):
            self.lbl_estado.config(
                text=f"{texto_intro}No llevas {self.lance_actual}, así que no puedes envidar. Decide tu Compañero."
            )
            self.poner_botones_sin_jugada()
            return

        for jugador in orden:
            if jugador == "Tú":
                break
            if lj.jugador_puede_hablar(self.manos, jugador, self.lance_actual, ocho) and lj.evaluar_fuerza_bot(self.lance_actual, self.manos[jugador], ocho):
                if jugador in ("Rival 1", "Rival 2"):
                    self.apuesta_en_curso = 2
                    self.lbl_estado.config(
                        text=f"{texto_intro}{jugador} (antes de mano) envida: ¡ENVIDO 2 PIEDRAS a {self.lance_actual}!"
                    )
                    self.poner_botones_respuesta_envite()
                    return
                elif jugador == "Compañero":
                    self.lbl_estado.config(
                        text=f"{texto_intro}Tu Compañero (que va antes) dice: ¡ENVIDO 2 PIEDRAS a {self.lance_actual}!"
                    )
                    self.resolver_envite_companero(2)
                    return

        quien_empieza = "Eres mano." if orden[0] == "Tú" else f"Pasaron hasta ti (mano: {orden[0]})."
        self.lbl_estado.config(text=f"{texto_intro}{quien_empieza} Tu turno a {self.lance_actual}: ¿Pasas, envidas o echas órdago?")
        self.poner_botones_turno_jugador()

    def poner_botones_turno_jugador(self):
        for w in self.frame_acciones.winfo_children():
            w.destroy()
        tk.Button(self.frame_acciones, text="Pasar", command=self.jugador_pasa, bg="#95a5a6", fg="white", font=("Arial", 12, "bold"), width=14, pady=8, cursor="hand2").grid(row=0, column=0, padx=8)
        tk.Button(self.frame_acciones, text="Envido (2 piedras)", command=lambda: self.jugador_apuesta(2), bg="#3498db", fg="white", font=("Arial", 12, "bold"), width=18, pady=8, cursor="hand2").grid(row=0, column=1, padx=8)
        tk.Button(self.frame_acciones, text="¡ÓRDAGO!", command=self.jugador_ordago, bg="#e74c3c", fg="white", font=("Arial", 12, "bold"), width=14, pady=8, cursor="hand2").grid(row=0, column=2, padx=8)

    def poner_botones_sin_jugada(self):
        for w in self.frame_acciones.winfo_children():
            w.destroy()
        tk.Button(self.frame_acciones, text="Envido (2 piedras)", state="disabled", bg="#bdc3c7", font=("Arial", 11, "bold"), width=18, pady=8).grid(row=0, column=0, padx=6)
        tk.Button(self.frame_acciones, text="¡ÓRDAGO!", state="disabled", bg="#bdc3c7", font=("Arial", 11, "bold"), width=13, pady=8).grid(row=0, column=1, padx=6)
        tk.Button(self.frame_acciones, text="Continuar (Habla tu Compañero)", command=self.resolver_lance_solo_companero, bg="#f39c12", fg="white", font=("Arial", 11, "bold"), width=26, pady=8, cursor="hand2").grid(row=0, column=2, padx=6)

    def resolver_lance_solo_companero(self):
        ocho = self.estado_partida["ocho_reyes"]
        orden = lj.orden_jugadores_mano(self.estado_partida)
        marc = self.estado_partida["marcador"]

        for jugador in orden:
            if jugador == "Tú":
                continue
            if lj.jugador_puede_hablar(self.manos, jugador, self.lance_actual, ocho) and lj.evaluar_fuerza_bot(self.lance_actual, self.manos[jugador], ocho):
                if jugador in ("Rival 1", "Rival 2"):
                    if lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Compañero"], ocho):
                        self.apuestas[self.lance_actual] = 2
                        self.siguiente_lance(f"{jugador} envidó 2 a {self.lance_actual} y tu Compañero dijo: ¡QUIERO!")
                    else:
                        marc["Pareja Rival"] += 1
                        self.actualizar_marcador_visual()
                        self.apuestas[self.lance_actual] = 0
                        self.siguiente_lance(f"{jugador} envidó 2 a {self.lance_actual} y tu Compañero no quiso (+1 para rivales).")
                    return
                elif jugador == "Compañero":
                    self.resolver_envite_companero(2)
                    return

        self.apuestas[self.lance_actual] = 1
        self.siguiente_lance(f"Tanto tu Compañero como los rivales pasan a {self.lance_actual} (1 piedra en juego).")

    def jugador_pasa(self):
        ocho = self.estado_partida["ocho_reyes"]
        orden = lj.orden_jugadores_mano(self.estado_partida)
        idx_tu = orden.index("Tú")

        for jugador in orden[idx_tu + 1:]:
            if lj.jugador_puede_hablar(self.manos, jugador, self.lance_actual, ocho) and lj.evaluar_fuerza_bot(self.lance_actual, self.manos[jugador], ocho):
                if jugador in ("Rival 1", "Rival 2"):
                    self.apuesta_en_curso = 2
                    self.lbl_estado.config(text=f"Pasas. {jugador} dice: ¡ENVIDO 2 PIEDRAS a {self.lance_actual}!")
                    self.poner_botones_respuesta_envite()
                    return
                elif jugador == "Compañero":
                    self.resolver_envite_companero(2)
                    return

        self.apuestas[self.lance_actual] = 1
        self.siguiente_lance(f"Todos pasan a {self.lance_actual} (1 piedra en juego).")

    def resolver_envite_companero(self, cantidad):
        ocho = self.estado_partida["ocho_reyes"]
        rival_quiere = (
            lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Rival 1"], ocho) or
            lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Rival 2"], ocho)
        )
        if rival_quiere:
            self.apuestas[self.lance_actual] = cantidad
            self.siguiente_lance(f"Tu Compañero envida {cantidad} a {self.lance_actual} y los rivales dicen: ¡QUIERO!")
        else:
            self.estado_partida["marcador"]["Tu Pareja"] += 1
            self.actualizar_marcador_visual()
            self.apuestas[self.lance_actual] = 0
            self.siguiente_lance(f"Tu Compañero envida {cantidad} a {self.lance_actual}, los rivales no quieren (+1 piedra para vosotros).")

    def jugador_apuesta(self, cantidad):
        ocho = self.estado_partida["ocho_reyes"]
        self.apuesta_en_curso = cantidad
        rival_quiere = (
            lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Rival 1"], ocho) or
            lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Rival 2"], ocho)
        )
        if rival_quiere:
            if cantidad < 6 and random.random() < 0.35:
                nueva_apuesta = cantidad + 2
                self.apuesta_en_curso = nueva_apuesta
                self.lbl_estado.config(text=f"Envidas {cantidad}. Rival dice: ¡QUIERO Y SUBO A {nueva_apuesta} PIEDRAS!")
                self.poner_botones_respuesta_envite()
            else:
                self.apuestas[self.lance_actual] = cantidad
                self.siguiente_lance(f"Los rivales dicen: ¡QUIERO! ({cantidad} piedras en juego en {self.lance_actual}).")
        else:
            deje = 1 if cantidad == 2 else (cantidad - 2)
            self.estado_partida["marcador"]["Tu Pareja"] += deje
            self.actualizar_marcador_visual()
            self.apuestas[self.lance_actual] = 0
            self.siguiente_lance(f"Los rivales no quieren {self.lance_actual}. Sumáis +{deje} piedra(s) de deje.")

    def jugador_ordago(self):
        ocho = self.estado_partida["ocho_reyes"]
        rival_quiere = random.random() < 0.30 and (
            lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Rival 1"], ocho) or
            lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Rival 2"], ocho)
        )
        if rival_quiere:
            self.apuestas[self.lance_actual] = 40
            self.siguiente_lance(f"¡¡Los rivales dicen: QUIERO EL ÓRDAGO EN {self.lance_actual.upper()}!!")
        else:
            self.estado_partida["marcador"]["Tu Pareja"] += 1
            self.actualizar_marcador_visual()
            self.apuestas[self.lance_actual] = 0
            self.siguiente_lance(f"Los rivales rechazan el órdago en {self.lance_actual}. Sumáis +1 piedra.")

    def poner_botones_respuesta_envite(self):
        for w in self.frame_acciones.winfo_children():
            w.destroy()
        subida = self.apuesta_en_curso + 2
        tk.Button(self.frame_acciones, text=f"Quiero ({self.apuesta_en_curso})", command=self.aceptar_envite_rival, bg="#2ecc71", fg="black", font=("Arial", 11, "bold"), width=15, pady=8, cursor="hand2").grid(row=0, column=0, padx=6)
        tk.Button(self.frame_acciones, text="No quiero (Dejar)", command=self.rechazar_envite_rival, bg="#95a5a6", fg="white", font=("Arial", 11, "bold"), width=16, pady=8, cursor="hand2").grid(row=0, column=1, padx=6)
        tk.Button(self.frame_acciones, text=f"Subir a {subida}", command=lambda: self.jugador_apuesta(subida), bg="#3498db", fg="white", font=("Arial", 11, "bold"), width=14, pady=8, cursor="hand2").grid(row=0, column=2, padx=6)
        tk.Button(self.frame_acciones, text="¡ÓRDAGO!", command=self.jugador_ordago, bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), width=12, pady=8, cursor="hand2").grid(row=0, column=3, padx=6)

    def aceptar_envite_rival(self):
        self.apuestas[self.lance_actual] = self.apuesta_en_curso
        self.siguiente_lance(f"Aceptas el envite ({self.apuesta_en_curso} piedras en juego en {self.lance_actual}).")

    def rechazar_envite_rival(self):
        ocho = self.estado_partida["ocho_reyes"]
        if lj.evaluar_fuerza_bot(self.lance_actual, self.manos["Compañero"], ocho):
            if self.apuesta_en_curso < 6 and random.random() < 0.30:
                nueva = self.apuesta_en_curso + 2
                messagebox.showinfo("¡Interviene tu Compañero!", f"Tú ibas a dejarlo, pero tu Compañero dice:\n¡QUIERO Y SUBO A {nueva} PIEDRAS!")
                self.resolver_envite_companero(nueva)
            else:
                messagebox.showinfo("¡Interviene tu Compañero!", f"Tú ibas a dejarlo, pero tu Compañero dice:\n¡QUIERO LAS {self.apuesta_en_curso} PIEDRAS!")
                self.apuestas[self.lance_actual] = self.apuesta_en_curso
                self.siguiente_lance(f"Tu Compañero aceptó el envite ({self.apuesta_en_curso} piedras en juego en {self.lance_actual}).")
            return

        deje = 1 if self.apuesta_en_curso == 2 else (self.apuesta_en_curso - 2)
        self.estado_partida["marcador"]["Pareja Rival"] += deje
        self.actualizar_marcador_visual()
        self.apuestas[self.lance_actual] = 0
        self.siguiente_lance(f"Ni tú ni tu Compañero queréis {self.lance_actual}. La Pareja Rival suma +{deje} piedra(s).")

    def resolver_conteo_final(self):
        lineas = lj.calcular_conteo_mano(self.manos, self.apuestas, self.estado_partida)
        self.actualizar_marcador_visual()
        datos.guardar_partida(self.estado_partida)
        messagebox.showinfo("Conteo de la Mano", "\n".join(lineas))

        marc = self.estado_partida["marcador"]
        if marc["Tu Pareja"] >= 40 or marc["Pareja Rival"] >= 40:
            self.finalizar_partida()
        else:
            self.empezar_mano()

    def finalizar_partida(self):
        marc = self.estado_partida["marcador"]
        ganador = "Tu Pareja" if marc["Tu Pareja"] >= 40 else "Pareja Rival"
        messagebox.showinfo("¡¡FIN DE LA PARTIDA!!", f"Ganador: {ganador}\nResultado final: {marc['Tu Pareja']} - {marc['Pareja Rival']}")
        datos.registrar_historial_csv(self.estado_partida["jugador"], ganador, marc["Tu Pareja"], marc["Pareja Rival"])
        if "id_partida" in self.estado_partida:
            datos.eliminar_partida(self.estado_partida["id_partida"])
        self.mostrar_menu_principal()

    def guardar_y_salir(self):
        datos.guardar_partida(self.estado_partida)
        messagebox.showinfo("Guardado", "Partida guardada correctamente.")
        self.mostrar_menu_principal()