"""Interfaz pixel art del Palacio de los Vientos; reutiliza el motor de consola."""
import contextlib
import ctypes
import hashlib
import inspect
import io
from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox, simpledialog

import main as juego
import estado as mundo
import misiones


W, H = 720, 440
PASO = 12
ARTE = Path(__file__).with_name("arte")
FONDO = "#101d29"
PANEL = "#192b38"
ORO = "#e8d19a"
CLARO = "#edf0dc"
VERDE = "#75c59a"
ROJO = "#e68a86"


def nombre_corto(nombre):
    return nombre.split(" [")[0]


class PalacioVisual:
    def __init__(self, semilla=None):
        if sys.platform == "win32":
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except (AttributeError, OSError):
                pass
        self.ventana = tk.Tk()
        self.ventana.title("El Ascenso de Vaati | Palacio de los Vientos")
        self.ventana.configure(bg=FONDO)
        self.ventana.resizable(False, False)
        self.partida = None
        self.posicion = [W // 2, H // 2]
        self.direccion = "abajo"
        self.paso_animado = 0
        self.puertas = []
        self.origen_entrada = None
        self.lado_entrada = None
        self.guia_ruta = None
        self.vasijas = {}
        self.pantalla = "Crónica"
        self.cronica = []
        self.menu = None
        self.vida = 5
        self.impulso = 0
        self.proteccion = 0
        self.enemigo_hp = 0
        self.jefe_hp = 0
        self.ultimo_codigo = "preparar"
        self.imagenes = {
            archivo.stem: tk.PhotoImage(file=str(archivo))
            for archivo in ARTE.glob("*.png")
        }
        if "sala_palacio" not in self.imagenes:
            raise FileNotFoundError("Falta la carpeta arte. Conserva la carpeta codigo completa.")

        exterior = tk.Frame(self.ventana, bg=FONDO)
        exterior.pack(padx=18, pady=13)
        cabecera = tk.Frame(exterior, bg=FONDO)
        cabecera.pack(fill="x", pady=(0, 12))
        tk.Label(cabecera, text="✦  EL ASCENSO DE VAATI",
                 font=("Georgia", 21, "bold"), fg=ORO, bg=FONDO).pack(side="left")
        tk.Label(cabecera, text="PALACIO DE LOS VIENTOS   •   AVENTURA ALGORÍTMICA",
                 font=("Consolas", 9, "bold"), fg="#9bb9bd", bg=FONDO).pack(
                     side="right", pady=(8, 0))

        cuerpo = tk.Frame(exterior, bg=FONDO)
        cuerpo.pack()
        izquierda = tk.Frame(cuerpo, bg=FONDO)
        izquierda.pack(side="left")
        self.lugar = tk.Label(izquierda, bg=PANEL, fg=CLARO,
                              font=("Georgia", 14, "bold"), anchor="w",
                              padx=14, pady=8)
        self.lugar.pack(fill="x", pady=(0, 5))
        self.lienzo = tk.Canvas(izquierda, width=W, height=H, bg="#243947",
                                highlightthickness=2, highlightbackground="#a78c5c")
        self.lienzo.pack()
        self.lienzo.bind("<Button-1>", self.clic)
        self.pista = tk.Label(izquierda, bg="#091c28", fg="#ffffff",
                              font=("Consolas", 10, "bold"), anchor="w",
                              justify="left", wraplength=690, padx=12,
                              text="WASD / FLECHAS  MOVER   •   CAMINA HASTA UNA PUERTA")
        self.pista.pack(fill="x", pady=(5, 0), ipady=6)

        lateral = tk.Frame(cuerpo, bg=PANEL, width=334, height=508,
                           highlightbackground="#a78c5c", highlightthickness=2)
        lateral.pack(side="left", padx=(12, 0), fill="y")
        lateral.pack_propagate(False)
        self.hud = tk.Label(lateral, bg=PANEL, fg=ORO, font=("Consolas", 11, "bold"),
                            justify="left", anchor="nw", padx=12, pady=10)
        self.hud.pack(fill="x")
        self.guia = tk.Label(lateral, bg="#264954", fg="#f7e1a9",
                             font=("Consolas", 10, "bold"), justify="left",
                             anchor="w", wraplength=294, padx=10, pady=9)
        self.guia.pack(fill="x", padx=9, pady=(0, 8))
        acciones = tk.Frame(lateral, bg=PANEL)
        acciones.pack(fill="x", padx=9, pady=(0, 8))
        self.boton_atacar = tk.Button(
            acciones, text="⚔ ATACAR", command=self.atacar, width=10,
            bg="#795047", fg="white", activebackground="#ae6b50",
            relief="flat", font=("Consolas", 10, "bold"))
        self.boton_atacar.pack(side="left", padx=(0, 4), ipady=5)
        self.boton_curar = tk.Button(
            acciones, text="♥ CURAR", command=self.curar, width=9,
            bg="#396c5d", fg="white", activebackground="#569c78",
            relief="flat", font=("Consolas", 10, "bold"))
        self.boton_curar.pack(side="left", padx=(0, 4), ipady=5)
        self.boton_abrir = tk.Button(
            acciones, text="◆ ABRIR", command=self.interactuar, width=9,
            bg="#4a607c", fg="white", activebackground="#6c8dae",
            relief="flat", font=("Consolas", 10, "bold"))
        self.boton_abrir.pack(side="left", ipady=5)
        tk.Frame(lateral, bg="#9d865c", height=2).pack(fill="x", padx=10)
        self.titulo_panel = tk.Label(lateral, text="CÓDIGO EN ACCIÓN",
                                     bg=PANEL, fg=VERDE,
                                     font=("Consolas", 12, "bold"), anchor="w", padx=12)
        self.titulo_panel.pack(fill="x", pady=(12, 5))
        self.texto = tk.Text(lateral, bg="#10212c", fg="#e4e8d8",
                             insertbackground=CLARO, wrap="word", width=38,
                             font=("Consolas", 9), relief="flat", padx=9,
                             pady=8, height=9, state="disabled")
        self.texto.pack(fill="x", padx=10)
        self.explicacion = tk.Label(lateral, bg=PANEL, fg="#bacbc3",
                                    font=("Consolas", 9), justify="left",
                                    wraplength=300, padx=11, pady=10)
        self.explicacion.pack(fill="x")

        controles = tk.Frame(exterior, bg="#172b38", padx=8, pady=6)
        controles.pack(fill="x", pady=(10, 0))
        for i, (tecla, texto) in enumerate((
                ("WASD", "Mover"), ("E", "Interactuar"), ("ESP", "Atacar"),
                ("I", "Bolsa"), ("M", "Mapa"), ("Q", "Misiones"),
                ("H", "Crónica"), ("U", "Objeto"), ("Z", "Deshacer"),
                ("R", "Ruta BFS"), ("F", "Explorar"), ("O", "Ocarina"),
                ("B", "Ranking"), ("C", "Curar"), ("TAB", "Ayuda"),
                ("ESC", "Cerrar"))):
            bloque = tk.Frame(controles, bg="#172b38")
            bloque.grid(row=i // 8, column=i % 8, sticky="w", padx=4, pady=3)
            tk.Label(bloque, text=tecla, bg="#34566a", fg=ORO,
                     font=("Consolas", 9, "bold"), padx=5).pack(side="left")
            tk.Label(bloque, text=texto, bg="#172b38", fg=CLARO,
                     font=("Consolas", 9), padx=4).pack(side="left")

        self.ventana.bind_all("<KeyPress>", self.tecla)
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.ejecutar(lambda: self._iniciar(semilla), "preparar")
        if self.partida:
            nombre = simpledialog.askstring("Tu héroe", "¿Cómo se llama tu héroe?",
                                            parent=self.ventana)
            self.partida["heroe"] = (nombre or "Link").strip()[:20] or "Link"
            self.ejecutar(lambda: juego.revisar_misiones(self.partida), "misiones")
            self.pista.config(text="PRIMERO ROMPE LA VASIJA CON E: HAY UNA JARRA. "
                                   "LUEGO SIGUE LA PUERTA DORADA.")
        self.ventana.focus_set()

    def _iniciar(self, semilla):
        juego.mostrar_encabezado()
        self.partida = juego.preparar_partida(semilla)
        if self.partida:
            self.partida["modo_grafico"] = True
            for i, sala in enumerate(self.partida["grafo"].vertices()):
                recompensa = ("jarra" if i == 0 else "corazon" if i == 1
                              else ("corazon", "rupias", "jarra")[i % 3])
                self.vasijas[sala] = {
                    "x": 275 if i % 2 == 0 else 505,
                    "y": 235 if i % 2 == 0 else 260,
                    "rota": False,
                    "corazon": False,
                    "recompensa": recompensa,
                }

    def entrada(self, mensaje):
        respuesta = simpledialog.askstring("El Palacio de los Vientos", mensaje,
                                            parent=self.ventana)
        return respuesta if respuesta is not None else ""

    def escribir(self, contenido, reemplazar=False):
        self.texto.configure(state="normal")
        if reemplazar:
            self.texto.delete("1.0", "end")
        self.texto.insert("end", contenido)
        self.texto.see("end" if not reemplazar else "1.0")
        self.texto.configure(state="disabled")

    def mostrar_codigo(self, clave):
        fichas = {
            "preparar": (juego.preparar_partida, "grafo = mazmorra.construir_grafo",
                         "La mazmorra recursiva se convierte en grafo. Cada sala será un vértice."),
            "mover": (juego.accion_moverse, 'partida["sala"] = destino',
                      "La arista elegida cambia la posición; historial, cola y misiones reaccionan."),
            "cofre": (juego.intentar_recoger_tesoro, "inventario.agregar_objeto",
                      "El cofre entra en la lista de objetos y se marca recogido en el diccionario."),
            "vasija": (juego.inventario.agregar_objeto, "inventario.append",
                        "Una vasija de cada sala da recursos; la Jarra entra en la lista del inventario."),
            "enemigo": (juego.aplicar_evento, 'tipo == "enemigo"',
                        "La cola entrega un encuentro; al vencer se registra en el estado."),
            "eventos": (juego.accion_explorar, "procesar_multiples_eventos",
                        "La cola FIFO resuelve varios eventos en el orden en que llegaron."),
            "misiones": (juego.revisar_misiones, "misiones.revisar_misiones",
                         "El árbol comprueba condiciones y abre puertas cuando corresponde."),
            "mapa": (juego.accion_mapa, 'partida["grafo"].dfs',
                     "DFS recorre las salas alcanzables sin cruzar puertas selladas."),
            "ruta": (juego.accion_ruta, 'partida["grafo"].ruta_mas_corta',
                     "BFS encuentra la ruta con menos saltos entre dos salas."),
            "deshacer": (juego.revertir_accion, 'partida["sala"] = anterior',
                         "La pila devuelve la posición anterior; lo descubierto permanece."),
            "usar": (juego.accion_usar_objeto, "inventario.usar_objeto",
                     "La lista del inventario registra el uso y la pila conserva la acción."),
        }
        funcion, patron, explicacion = fichas.get(clave, fichas["mover"])
        lineas, inicio = inspect.getsourcelines(funcion)
        indice = max((i for i, linea in enumerate(lineas) if patron in linea), default=1)
        desde, hasta = max(0, indice - 1), min(len(lineas), indice + 3)
        fragmento = "".join(f"{inicio + i:>3}  {lineas[i]}" for i in range(desde, hasta))
        self.titulo_panel.config(text="CÓDIGO EN ACCIÓN")
        self.explicacion.config(text=explicacion)
        self.escribir(f"{Path(inspect.getsourcefile(funcion)).name}\n"
                      f"función: {funcion.__name__}\n"
                      f"{'─' * 32}\n{fragmento}", reemplazar=True)
        self.ultimo_codigo = clave

    def ejecutar(self, funcion, codigo=None):
        salida = io.StringIO()
        entrada_previa = juego.leer_entrada
        try:
            juego.leer_entrada = self.entrada
            with contextlib.redirect_stdout(salida):
                funcion()
        except SystemExit:
            self.ventana.destroy()
            return
        except Exception as error:
            messagebox.showerror("Error del juego", str(error), parent=self.ventana)
            raise
        finally:
            juego.leer_entrada = entrada_previa
        nuevo = salida.getvalue().strip()
        if nuevo:
            if self.partida and len(nuevo) > 1500:
                nuevo = ("El Palacio de los Vientos se despliega ante ti.\n"
                         "Camina hasta una puerta para explorar sus salas.")
            self.cronica.append(nuevo)
            ultimas = [linea.strip() for linea in nuevo.splitlines() if linea.strip()]
            aviso = next((linea for linea in reversed(ultimas)
                          if not linea[0].isdigit() and "Puertas de la sala" not in linea),
                         ultimas[-1])
            self.pista.config(text=aviso[:100])
        if codigo:
            self.mostrar_codigo(codigo)
        if self.partida:
            if self.partida.get("enemigo_pendiente") and not self.enemigo_hp:
                self.enemigo_hp = 3
            if self.partida.get("jefe_pendiente") and not self.jefe_hp:
                self.jefe_hp = 6
            self.dibujar()
            if self.partida.get("terminada"):
                messagebox.showinfo("Fin de la aventura", "¡Hyrule está a salvo!",
                                    parent=self.ventana)
                self.ventana.destroy()
                return
        try:
            if self.ventana.winfo_exists():
                self.ventana.focus_set()
        except tk.TclError:
            pass

    def tema(self, sala):
        texto = sala.lower()
        if sala == self.partida["jefe"]:
            return "jefe"
        if any(t in texto for t in ("jardín", "minish", "raíces", "picori", "fuente")):
            return "bosque"
        if any(t in texto for t in ("agua", "acueducto", "nubes", "cristal")):
            return "agua"
        if any(t in texto for t in ("biblioteca", "archivo", "santuario", "capilla")):
            return "biblioteca"
        return "palacio"

    def colocar_puertas(self, vecinos):
        lados = [[], [], [], []]  # norte, este, sur, oeste
        retorno = self.origen_entrada if self.origen_entrada in vecinos else None
        libres = [lado for lado in range(4) if lado != self.lado_entrada]
        for i, sala in enumerate(vecinos):
            if sala == retorno and self.lado_entrada is not None:
                lado = self.lado_entrada
            else:
                ocupados = sum(len(lados[lado]) for lado in libres)
                lado = libres[ocupados % len(libres)]
            lados[lado].append((i, sala))
        resultado = []
        for lado, grupo in enumerate(lados):
            for lugar, (indice, destino) in enumerate(grupo):
                fraccion = (lugar + 1) / (len(grupo) + 1)
                if lado == 0:
                    x, y = int(95 + fraccion * 530), 55
                elif lado == 1:
                    x, y = 665, int(75 + fraccion * 290)
                elif lado == 2:
                    x, y = int(95 + fraccion * 530), 386
                else:
                    x, y = 55, int(75 + fraccion * 290)
                resultado.append((indice, destino, x, y, lado))
        return resultado

    def objetivo_actual(self):
        """Devuelve instrucción y ruta real según el grafo y el estado actual."""
        p = self.partida
        sala = p["sala"]
        datos = mundo.obtener_sala(p["estado"], sala)
        if p.get("enemigo_pendiente"):
            return f"VENCE AL {self.nombre_enemigo()}", (
                "Ataca con Espacio o el botón. El enemigo responde tras cada golpe."
            ), None
        if p.get("jefe_pendiente"):
            return "VENCE A VAATI", (
                "Ataca con Espacio o el botón. Cura con C si tienes un objeto."
            ), None
        if datos and datos["tesoro"] and not datos["recogido"]:
            return "ABRE EL COFRE", "Acércate al cofre y pulsa E.", None
        if p.get("vaati_derrotado"):
            return "AVENTURA COMPLETA", "Explora libremente o cierra el juego.", None

        bloqueadas = mundo.aristas_bloqueadas(p["estado"])
        recogidos = mundo.contar_tesoros_recogidos(p["estado"])
        necesarios = min(3, mundo.contar_cofres(p["estado"],
                                                juego.mazmorra.OBJETO_JEFE))
        if recogidos >= necesarios:
            ruta = p["grafo"].ruta_mas_corta(sala, p["jefe"], bloqueadas)
            if ruta:
                return "LLEGA A VAATI", f"Puerta del jefe abierta · {len(ruta)-1} salas.", ruta

        objetivos = []
        for destino in p["grafo"].vertices():
            info = mundo.obtener_sala(p["estado"], destino)
            if destino == p["jefe"] or not info["tesoro"] or info["recogido"]:
                continue
            ruta = p["grafo"].ruta_mas_corta(sala, destino, bloqueadas)
            if ruta:
                objetivos.append(ruta)
        if objetivos and recogidos < necesarios:
            ruta = min(objetivos, key=len)
            return (f"BUSCA COFRES  {recogidos}/{necesarios}",
                    f"Ezlo señala {nombre_corto(ruta[-1])} · {len(ruta)-1} salas.", ruta)
        posibles = []
        for destino in p["grafo"].vertices():
            info = mundo.obtener_sala(p["estado"], destino)
            if info["visitada"]:
                continue
            ruta = p["grafo"].ruta_mas_corta(sala, destino, bloqueadas)
            if ruta:
                posibles.append(ruta)
        if posibles:
            ruta = min(posibles, key=len)
            return "EXPLORA EL PALACIO", f"Visita {nombre_corto(ruta[-1])}.", ruta
        return "REVISA TUS MISIONES", "Pulsa Q para ver qué falta completar.", None

    def dibujar_puerta(self, indice, destino, x, y, lado):
        c = self.lienzo
        sello = mundo.motivo_sello(self.partida["estado"],
                                  self.partida["sala"], destino)
        activa = not sello
        recomendada = bool(self.guia_ruta and len(self.guia_ruta) > 1
                           and destino == self.guia_ruta[1])
        regreso = destino == self.origen_entrada
        color = "#e4c38a" if activa else "#db7485"
        horizontal = lado in (0, 2)
        ancho, alto = (45, 25) if horizontal else (29, 38)
        c.create_rectangle(x - ancho - 7, y - alto - 7,
                           x + ancho + 7, y + alto + 7,
                           fill="#65747a",
                           outline="#ffe178" if recomendada else
                           "#75bdda" if regreso else "#b2a789",
                           width=5 if recomendada else 3)
        c.create_rectangle(x - ancho, y - alto, x + ancho, y + alto,
                           fill="#553b30", outline="#231f27", width=3)
        # Dos hojas de madera, tablones, bisagras y pomos.
        for desplazamiento in (-1, 1):
            xa = x - ancho + 5 if desplazamiento == -1 else x + 2
            xb = x - 2 if desplazamiento == -1 else x + ancho - 5
            c.create_rectangle(xa, y - alto + 5, xb, y + alto - 5,
                               fill="#876045", outline="#d1a571", width=2)
            for xx in range(int(xa) + 8, int(xb) - 2, 11):
                c.create_line(xx, y - alto + 7, xx, y + alto - 7,
                              fill="#6a4835", width=2)
            c.create_rectangle(xb - 9 if desplazamiento == -1 else xa + 6,
                               y - 3, xb - 4 if desplazamiento == -1 else xa + 11,
                               y + 3, fill="#f3d288")
        c.create_rectangle(x - 9, y - alto - 2, x + 9, y - alto + 7,
                           fill="#3e5361", outline=color, width=2)
        if sello:
            c.create_rectangle(x - 12, y - 12, x + 12, y + 12,
                               fill="#713b51", outline="#f0a2ae", width=2)
            c.create_text(x, y, text="✕", fill="#fff1db",
                          font=("Consolas", 14, "bold"))
        etiqueta = nombre_corto(destino)
        if recomendada:
            etiqueta = "★ SIGUE: " + etiqueta
        elif regreso:
            etiqueta = "↩ VOLVER: " + etiqueta
        elif destino == self.partida["jefe"]:
            etiqueta = "CÁMARA DE VAATI"
        elif not mundo.obtener_sala(self.partida["estado"], destino)["visitada"]:
            etiqueta = "???  " + etiqueta
        dy = 42 if lado == 0 else -42 if lado == 2 else 48
        x_etiqueta = x
        if lado == 1:
            x_etiqueta = x - 110
            dy = 0
        if lado == 3:
            x_etiqueta = x + 110
            dy = 0
        c.create_rectangle(x_etiqueta - 98, y + dy - 14,
                           x_etiqueta + 98, y + dy + 14,
                           fill="#071620", outline="#9bb4b4", width=2)
        c.create_text(x_etiqueta, y + dy, text=etiqueta[:21] + ("…" if len(etiqueta) > 21 else ""),
                      fill="#ffe178" if recomendada else "#8bd5e5" if regreso else
                      CLARO if activa else ROJO,
                      font=("Consolas", 9, "bold"))

    def dibujar(self):
        p = self.partida
        self.lugar.config(text="  " + nombre_corto(p["sala"]))
        titulo, detalle, self.guia_ruta = self.objetivo_actual()
        siguiente = ("\nSiguiente puerta: " + nombre_corto(self.guia_ruta[1])
                     if self.guia_ruta and len(self.guia_ruta) > 1 else "")
        self.guia.config(text=f"OBJETIVO · {titulo}\n{detalle}{siguiente}")
        descubiertas = len(mundo.salas_visitadas(p["estado"]))
        completas = misiones.contar_completadas(p["misiones"])
        self.hud.config(text=f"✦  {p['heroe'].upper()}\n"
                             f"♥  {'♥' * self.vida}{'♡' * (5-self.vida)}\n"
                             f"◆  {p['estado']['rupias']:>3} RUPIAS\n"
                             f"▣  SALAS       {descubiertas:>2}/{p['grafo'].num_vertices():<2}\n"
                             f"✧  MISIONES    {completas:>2}/{misiones.contar_misiones(p['misiones']):<2}")
        c = self.lienzo
        c.delete("all")
        clave_sala = nombre_corto(p["sala"])
        clave = "habitacion_" + hashlib.sha1(clave_sala.encode("utf-8")).hexdigest()[:10]
        fondo = "sala_jefe" if p["sala"] == p["jefe"] else clave
        c.create_image(0, 0, image=self.imagenes.get(
            fondo, self.imagenes["sala_" + self.tema(p["sala"])]),
                       anchor="nw")
        self.puertas = self.colocar_puertas(p["grafo"].vecinos(p["sala"]))
        for indice, destino, x, y, lado in self.puertas:
            self.dibujar_puerta(indice, destino, x, y, lado)
        datos = mundo.obtener_sala(p["estado"], p["sala"])
        if datos and datos["tesoro"] and not datos["recogido"]:
            c.create_image(360, 105, image=self.imagenes["cofre"])
            c.create_rectangle(318, 124, 402, 150,
                               fill="#071620", outline=ORO, width=2)
            c.create_text(360, 137, text="COFRE", fill=ORO,
                          font=("Consolas", 11, "bold"))
        if p["sala"] == p["jefe"] and not p.get("vaati_derrotado"):
            c.create_image(360, 142, image=self.imagenes["vaati"])
            c.create_rectangle(278, 63, 442, 99,
                               fill="#180d27", outline="#f5b4d9", width=2)
            c.create_text(360, 82, text=f"VAATI  {'◆' * self.jefe_hp}",
                          fill="#f5b4d9", font=("Consolas", 14, "bold"))
        if p.get("enemigo_pendiente"):
            ex, ey = 435, 212
            enemigo = self.nombre_enemigo()
            color_enemigo = {"KEESE": "#655484", "OCTOROK": "#8f6842",
                             "CHUCHU": "#a15c69"}.get(enemigo, "#7b3e37")
            c.create_oval(ex - 25, ey - 15, ex + 25, ey + 15,
                          fill=color_enemigo, outline="#e8a16f", width=4)
            c.create_polygon(ex - 12, ey - 10, ex - 5, ey - 24,
                             ex + 2, ey - 10, fill="#a65d43")
            c.create_polygon(ex + 5, ey - 10, ex + 12, ey - 24,
                             ex + 19, ey - 10, fill="#a65d43")
            for ojo in (-9, 9):
                c.create_rectangle(ex + ojo - 3, ey - 5, ex + ojo + 2, ey,
                                   fill="#fae890")
            c.create_rectangle(ex - 92, ey + 15, ex + 92, ey + 43,
                               fill="#071620", outline=ROJO, width=2)
            c.create_text(ex, ey + 29, text=f"{enemigo}  {'◆' * self.enemigo_hp}",
                          fill=ROJO, font=("Consolas", 11, "bold"))
        vasija = self.vasijas.get(p["sala"])
        if vasija:
            vx, vy = vasija["x"], vasija["y"]
            if not vasija["rota"]:
                c.create_oval(vx - 28, vy - 20, vx + 28, vy + 25,
                              outline="#f4d18a", width=2)
                c.create_rectangle(vx - 14, vy - 16, vx + 14, vy + 15,
                                   fill="#a46543", outline="#eec48a", width=3)
                c.create_rectangle(vx - 18, vy - 20, vx + 18, vy - 12,
                                   fill="#d4935b", outline="#f7d394", width=2)
                c.create_rectangle(vx - 5, vy - 2, vx + 5, vy + 9,
                                   fill="#dbad73")
                c.create_rectangle(vx - 46, vy + 27, vx + 46, vy + 49,
                                   fill="#071620", outline="#f4d18a")
                c.create_text(vx, vy + 38, text="VASIJA · E", fill="#fff0c7",
                              font=("Consolas", 10, "bold"))
            elif vasija["corazon"]:
                c.create_oval(vx - 25, vy - 25, vx + 25, vy + 25,
                              outline="#ff9a97", width=3)
                c.create_text(vx, vy, text="♥", fill="#fc6d77",
                              font=("Segoe UI Symbol", 30, "bold"))
                c.create_rectangle(vx - 55, vy + 28, vx + 55, vy + 50,
                                   fill="#071620", outline="#ff9a97")
                c.create_text(vx, vy + 39, text="CORAZÓN · E",
                              fill="#fff1eb", font=("Consolas", 10, "bold"))
            else:
                c.create_polygon(vx-17, vy+14, vx-7, vy, vx+1, vy+16,
                                 fill="#9c674e", outline="#deb289")
                c.create_polygon(vx+2, vy+17, vx+13, vy+4, vx+19, vy+17,
                                 fill="#9c674e", outline="#deb289")
        self.dibujar_link()
        self.actualizar_botones()

    def curativo_disponible(self):
        if not self.partida:
            return None
        return next((i for i, objeto in enumerate(self.partida["mochila"])
                     if objeto in ("Jarra Mágica", "Fragmento de Corazón")), None)

    def actualizar_botones(self):
        p = self.partida
        combate = bool(p.get("enemigo_pendiente") or p.get("jefe_pendiente"))
        self.boton_atacar.config(state="normal" if combate else "disabled")
        self.boton_curar.config(
            state="normal" if self.vida < 5 and self.curativo_disponible() is not None
            else "disabled")
        datos = mundo.obtener_sala(p["estado"], p["sala"])
        vasija = self.vasijas.get(p["sala"])
        self.boton_abrir.config(
            state="normal" if ((datos and datos["tesoro"] and not datos["recogido"])
                               or (vasija and (not vasija["rota"] or vasija["corazon"])))
            and not combate else "disabled")

    def curar(self):
        indice = self.curativo_disponible()
        if indice is None:
            self.pista.config(text="NO TIENES JARRA MÁGICA NI FRAGMENTO DE CORAZÓN.")
            return
        if self.vida == 5:
            self.pista.config(text="TUS CORAZONES ESTÁN COMPLETOS. GUARDA EL CURATIVO.")
            return
        self.usar_objeto(indice)

    def dibujar_link(self):
        c = self.lienzo
        c.delete("link")
        x, y = self.posicion
        c.create_oval(x - 16, y - 6, x + 16, y + 5,
                      fill="#122933", outline="", tags="link")
        clave = f"link_{self.direccion}_{self.paso_animado}"
        c.create_image(x, y + 2, image=self.imagenes[clave],
                       anchor="s", tags="link")

    def nombre_enemigo(self):
        if self.partida.get("jefe_pendiente"):
            return "VAATI"
        evento = str(self.partida["cola"][0]).lower() if self.partida["cola"] else ""
        for nombre in ("Moblin", "Keese", "Octorok", "Chuchu", "Darknut"):
            if nombre.lower() in evento:
                return nombre.upper()
        return "ENEMIGO"

    def animar_espada(self, jefe=False):
        c = self.lienzo
        c.delete("efecto_espada")
        x, y = self.posicion
        ex, ey = (360, 145) if jefe else (435, 212)
        c.create_line(x + 12, y - 35, x + 40, y - 58, x + 57, y - 27,
                      fill="#fff1bd", width=7, smooth=True, tags="efecto_espada")
        c.create_line(x + 14, y - 35, x + 40, y - 58, x + 57, y - 27,
                      fill="#f4bc5d", width=3, smooth=True, tags="efecto_espada")
        c.create_oval(ex - 38, ey - 35, ex + 38, ey + 35,
                      outline="#ffe478", width=5, tags="efecto_espada")
        c.create_rectangle(ex - 29, ey - 58, ex + 29, ey - 37,
                           fill="#091724", outline="#ffe478", tags="efecto_espada")
        c.create_text(ex, ey - 47, text="¡GOLPE!", fill="#fff4c6",
                      font=("Consolas", 10, "bold"), tags="efecto_espada")
        self.ventana.after(240, lambda: c.delete("efecto_espada"))

    def animar_respuesta_enemiga(self, nombre, protegido=False):
        if not self.ventana.winfo_exists():
            return
        c = self.lienzo
        c.delete("efecto_enemigo")
        x, y = self.posicion
        ex, ey = (360, 145) if nombre == "VAATI" else (435, 212)
        c.create_line(ex, ey, x, y - 20, fill="#ff7373", width=5,
                      dash=(8, 4), tags="efecto_enemigo")
        c.create_rectangle(3, 3, W - 3, H - 3, outline="#ed6767",
                           width=9, tags="efecto_enemigo")
        aviso = "CAPA BLOQUEÓ EL ATAQUE" if protegido else "¡TE ATACÓ!  -1 CORAZÓN"
        c.create_rectangle(x - 115, y + 20, x + 115, y + 50,
                           fill="#1b1220", outline="#ff8585",
                           tags="efecto_enemigo")
        c.create_text(x, y + 35, text=aviso, fill="#fff1e2",
                      font=("Consolas", 10, "bold"), tags="efecto_enemigo")
        self.ventana.after(320, lambda: c.delete("efecto_enemigo"))

    def animar_cura(self):
        c = self.lienzo
        c.delete("efecto_cura")
        x, y = self.posicion
        for radio in (27, 40, 54):
            c.create_oval(x-radio, y-25-radio, x+radio, y-25+radio,
                          outline="#80eab0", width=3, tags="efecto_cura")
        c.create_rectangle(x-102, y-102, x+102, y-73,
                           fill="#09241f", outline="#80eab0",
                           tags="efecto_cura")
        c.create_text(x, y-88, text="+ CORAZONES", fill="#d5ffe1",
                      font=("Consolas", 11, "bold"), tags="efecto_cura")
        self.ventana.after(420, lambda: c.delete("efecto_cura"))

    @staticmethod
    def punto_interior(x, y, lado):
        if lado == 0:
            return [x, y + 76]
        if lado == 1:
            return [x - 76, y]
        if lado == 2:
            return [x, y - 76]
        return [x + 76, y]

    def cruzar(self, indice):
        if not self.partida or self.partida.get("terminada"):
            return
        if self.partida.get("enemigo_pendiente") or self.partida.get("jefe_pendiente"):
            self.pista.config(text="EL ENEMIGO TE BLOQUEA. PULSA ESPACIO PARA ATACAR.")
            return
        vecinos = self.partida["grafo"].vecinos(self.partida["sala"])
        destino = vecinos[indice]
        sello = mundo.motivo_sello(self.partida["estado"],
                                  self.partida["sala"], destino)
        if sello:
            self.pista.config(text=f"PUERTA SELLADA  •  MISIÓN: {sello}")
            puerta = next(p for p in self.puertas if p[0] == indice)
            self.posicion = self.punto_interior(puerta[2], puerta[3], puerta[4])
            self.dibujar_link()
            return
        lectura_previa = juego.leer_opcion_numerica
        def seleccionar_una_vez(mensaje, minimo, maximo):
            juego.leer_opcion_numerica = lectura_previa
            return indice + 1
        try:
            juego.leer_opcion_numerica = seleccionar_una_vez
            origen = self.partida["sala"]
            puerta_salida = next(p for p in self.puertas if p[0] == indice)
            def mover():
                juego.accion_moverse(self.partida)
                if self.partida["sala"] != origen:
                    self.origen_entrada = origen
                    self.lado_entrada = (puerta_salida[4] + 2) % 4
                    retornos = self.colocar_puertas(
                        self.partida["grafo"].vecinos(self.partida["sala"]))
                    puerta = next(p for p in retornos if p[1] == origen)
                    self.posicion = self.punto_interior(
                        puerta[2], puerta[3], puerta[4])
                    self.direccion = ("abajo", "izquierda", "arriba", "derecha")[puerta[4]]
            self.ejecutar(mover, "mover")
            if self.partida.get("enemigo_pendiente"):
                self.pista.config(text=f"¡APARECIÓ UN {self.nombre_enemigo()}! "
                                       "PREPARA SU ATAQUE. PULSA ESPACIO O ATACAR.")
            elif self.partida.get("jefe_pendiente"):
                self.pista.config(text="¡VAATI TE DESAFÍA! ATACA CON ESPACIO. "
                                       "USA C O CURAR SI PIERDES CORAZONES.")
        finally:
            juego.leer_opcion_numerica = lectura_previa

    def tecla(self, evento):
        if not self.partida or self.partida.get("terminada"):
            return
        tecla = evento.keysym.lower()
        if self.menu and self.menu.winfo_exists():
            if tecla == "escape":
                self.cerrar_menu()
            return
        if isinstance(evento.widget, (tk.Entry, tk.Text)):
            return
        direcciones = {
            "w": (0, -PASO, "arriba"), "up": (0, -PASO, "arriba"),
            "s": (0, PASO, "abajo"), "down": (0, PASO, "abajo"),
            "a": (-PASO, 0, "izquierda"), "left": (-PASO, 0, "izquierda"),
            "d": (PASO, 0, "derecha"), "right": (PASO, 0, "derecha"),
        }
        if tecla not in direcciones:
            self.accion(tecla)
            return
        dx, dy, self.direccion = direcciones[tecla]
        if self.impulso:
            dx *= 2
            dy *= 2
            self.impulso -= 1
        self.paso_animado = 1 - self.paso_animado
        self.posicion[0] = max(34, min(W - 34, self.posicion[0] + dx))
        self.posicion[1] = max(37, min(H - 34, self.posicion[1] + dy))
        self.dibujar_link()
        for indice, _, x, y, _ in self.puertas:
            if abs(self.posicion[0] - x) < 32 and abs(self.posicion[1] - y) < 30:
                self.cruzar(indice)
                break

    def clic(self, evento):
        for indice, _, x, y, _ in self.puertas:
            if abs(evento.x - x) < 48 and abs(evento.y - y) < 30:
                self.cruzar(indice)
                break

    def accion(self, tecla):
        if not self.partida:
            return
        pantallas = {"i": "Bolsa", "m": "Mapa", "q": "Misiones",
                     "h": "Crónica", "tab": "Ayuda", "u": "Bolsa"}
        if tecla in pantallas:
            self.abrir_menu(pantallas[tecla])
            return
        if tecla == "e":
            self.interactuar()
            return
        if tecla == "space":
            self.atacar()
            return
        if tecla == "c":
            self.curar()
            return
        if tecla == "f" and (self.partida.get("enemigo_pendiente")
                            or self.partida.get("jefe_pendiente")):
            self.pista.config(text="PRIMERO VENCE AL ENEMIGO CON ESPACIO.")
            return
        if tecla == "z" and (self.partida.get("enemigo_pendiente")
                            or self.partida.get("jefe_pendiente")):
            self.partida["enemigo_pendiente"] = False
            self.partida["jefe_pendiente"] = False
            self.enemigo_hp = 0
            self.jefe_hp = 0
        funciones = {
            "f": juego.accion_explorar,
            "z": juego.accion_deshacer,
            "o": juego.accion_ocarina,
            "r": juego.accion_ruta,
            "b": juego.accion_ranking,
            "t": lambda p: juego.eventos.simular_turnos(p["combatientes"]),
        }
        if tecla in funciones:
            codigo = {"f": "eventos", "z": "deshacer", "o": "deshacer",
                      "r": "ruta"}.get(tecla)
            self.ejecutar(lambda: funciones[tecla](self.partida), codigo)

    def abrir_menu(self, nombre):
        if self.menu and self.menu.winfo_exists():
            self.menu.destroy()
        ventana = tk.Toplevel(self.ventana)
        self.menu = ventana
        ventana.title(nombre + " | Palacio de los Vientos")
        ventana.configure(bg=FONDO)
        ventana.transient(self.ventana)
        ventana.resizable(False, False)
        ventana.protocol("WM_DELETE_WINDOW", lambda: self.cerrar_menu())
        tk.Label(ventana, text="✦  " + nombre.upper(), bg=FONDO, fg=ORO,
                 font=("Georgia", 19, "bold"), padx=22, pady=15).pack(anchor="w")
        if nombre == "Mapa":
            self.mapa_grafico(ventana)
            self.mostrar_codigo("mapa")
        elif nombre == "Bolsa":
            tk.Label(ventana, text="Selecciona un objeto para usarlo. Los curativos restauran corazones.",
                     bg=FONDO, fg=CLARO, font=("Consolas", 10), padx=22).pack(anchor="w")
            for i, objeto in enumerate(self.partida["mochila"]):
                tk.Button(ventana, text=f"  {i + 1:02d}   ◆   {objeto}",
                          anchor="w", bg=PANEL, fg=CLARO,
                          activebackground="#426377", relief="flat",
                          font=("Consolas", 12), width=44, pady=7,
                          command=lambda ix=i: self.usar_objeto(ix)).pack(
                              padx=22, pady=3, fill="x")
            if not self.partida["mochila"]:
                tk.Label(ventana, text="La bolsa está vacía.",
                         bg=FONDO, fg=CLARO).pack(padx=22, pady=14)
        else:
            if nombre == "Misiones":
                lineas = []
                def recorrer(nodo, nivel=0):
                    lineas.append("   " * nivel + ("◆ " if nodo.completada else "◇ ") + nodo.nombre)
                    for hija in nodo.hijos:
                        recorrer(hija, nivel + 1)
                recorrer(self.partida["misiones"])
                contenido = "\n".join(lineas)
                self.mostrar_codigo("misiones")
            elif nombre == "Crónica":
                contenido = "\n\n".join(self.cronica[-12:]) or "Todavía no hay acontecimientos."
            else:
                contenido = ("WASD / FLECHAS  Caminar entre salas\n"
                             "E               Abrir un cofre cercano\n"
                             "ESPACIO         Atacar al enemigo\n"
                             "C               Curar con un objeto\n"
                             "I / U           Bolsa y uso de objetos\n"
                             "M               Mapa del grafo\n"
                             "Q               Árbol de misiones\n"
                             "H               Crónica de acciones\n"
                             "Z / O           Deshacer / Ocarina\n"
                             "F               Explorar eventos\n"
                             "R               Ruta más corta (BFS)\n"
                             "B / T           Ranking / turnos\n"
                             "ESC             Cerrar este menú")
            bloque = tk.Text(ventana, bg=PANEL, fg=CLARO, relief="flat",
                             font=("Consolas", 11), width=72, height=20,
                             wrap="word", padx=18, pady=14)
            bloque.pack(padx=20, pady=(8, 15))
            bloque.insert("1.0", contenido)
            bloque.configure(state="disabled")
        tk.Label(ventana, text="ESC para volver a la aventura", bg=FONDO,
                 fg=VERDE, font=("Consolas", 10), pady=10).pack()
        ventana.focus_set()

    def cerrar_menu(self):
        if self.menu and self.menu.winfo_exists():
            self.menu.destroy()
        self.menu = None
        self.ventana.focus_set()

    def mapa_grafico(self, ventana):
        from collections import deque
        p = self.partida
        canvas = tk.Canvas(ventana, width=780, height=490, bg="#10212c",
                           highlightthickness=2, highlightbackground="#a78c5c")
        canvas.pack(padx=18, pady=8)
        origen = juego.mazmorra.SALA_INICIAL
        niveles = {origen: 0}
        cola = deque([origen])
        while cola:
            sala = cola.popleft()
            for vecino in p["grafo"].vecinos(sala):
                if vecino not in niveles:
                    niveles[vecino] = niveles[sala] + 1
                    cola.append(vecino)
        grupos = {}
        for sala, nivel in niveles.items():
            grupos.setdefault(nivel, []).append(sala)
        max_nivel = max(grupos, default=0)
        puntos = {}
        for nivel, salas in grupos.items():
            for i, sala in enumerate(salas):
                x = int(75 + nivel * 630 / max(1, max_nivel))
                y = int(50 + (i + 1) * 390 / (len(salas) + 1))
                puntos[sala] = (x, y)
        dibujadas = set()
        for sala in puntos:
            for vecino in p["grafo"].vecinos(sala):
                clave = frozenset((sala, vecino))
                if clave in dibujadas:
                    continue
                dibujadas.add(clave)
                x1, y1 = puntos[sala]
                x2, y2 = puntos[vecino]
                bloqueada = mundo.motivo_sello(p["estado"], sala, vecino)
                canvas.create_line(x1, y1, x2, y2,
                                   fill=ROJO if bloqueada else "#76ae9d",
                                   width=4 if bloqueada else 2,
                                   dash=(5, 4) if bloqueada else ())
        for sala, (x, y) in puntos.items():
            datos = mundo.obtener_sala(p["estado"], sala)
            actual = sala == p["sala"]
            color = ORO if actual else VERDE if datos["visitada"] else "#546d78"
            canvas.create_oval(x-13, y-13, x+13, y+13,
                               fill=color, outline="#eef1dc", width=2)
            canvas.create_text(x, y, text="L" if actual else "◆" if datos["visitada"] else "?",
                               fill="#162a32", font=("Consolas", 10, "bold"))
            canvas.create_text(x, y+25, text=nombre_corto(sala)[:17],
                               fill=CLARO if datos["visitada"] else "#a8b8ba",
                               font=("Consolas", 9, "bold"))
        estado_ruta = tk.Label(ventana, text="Haz clic en una sala para ver su ruta desde Link.",
                               bg=FONDO, fg=ORO, font=("Consolas", 10),
                               wraplength=760, pady=5)
        estado_ruta.pack()
        if self.guia_ruta and len(self.guia_ruta) > 1:
            for a, b in zip(self.guia_ruta, self.guia_ruta[1:]):
                canvas.create_line(*puntos[a], *puntos[b], fill="#f3d37f",
                                   width=5, tags="ruta")
            canvas.tag_lower("ruta")
            estado_ruta.config(text="Ruta amarilla: objetivo recomendado. "
                                   "Haz clic en otra sala para consultar su camino.")
        def elegir_sala(evento):
            elegida = next((s for s, (x, y) in puntos.items()
                            if abs(evento.x-x) < 18 and abs(evento.y-y) < 18), None)
            if elegida is None:
                return
            canvas.delete("ruta")
            ruta = p["grafo"].ruta_mas_corta(
                p["sala"], elegida, mundo.aristas_bloqueadas(p["estado"]))
            if ruta is None:
                estado_ruta.config(text=f"{nombre_corto(elegida)}: ruta sellada. "
                                       "Completa las misiones para abrir las puertas.")
                return
            for a, b in zip(ruta, ruta[1:]):
                canvas.create_line(*puntos[a], *puntos[b], fill="#f3d37f",
                                   width=5, tags="ruta")
            canvas.tag_lower("ruta")
            estado_ruta.config(text=f"{nombre_corto(elegida)} · "
                                   f"{len(ruta)-1} salto(s) por BFS.")
        canvas.bind("<Button-1>", elegir_sala)
        tk.Label(ventana, text="DORADO: Link    VERDE: visitada    GRIS: desconocida    ROJO: puerta sellada",
                 bg=FONDO, fg=CLARO, font=("Consolas", 10)).pack()

    def interactuar(self):
        p = self.partida
        if p.get("enemigo_pendiente") or p.get("jefe_pendiente"):
            self.pista.config(text="EL ENEMIGO TE ATACA. USA ESPACIO O EL BOOMERANG.")
            return
        datos = mundo.obtener_sala(p["estado"], p["sala"])
        vasija = self.vasijas.get(p["sala"])
        disponibles = []
        if datos and datos["tesoro"] and not datos["recogido"]:
            disponibles.append(("cofre", 360, 105))
        if vasija and (not vasija["rota"] or vasija["corazon"]):
            disponibles.append(("vasija", vasija["x"], vasija["y"]))
        cercanos = [(abs(self.posicion[0]-x)+abs(self.posicion[1]-y), tipo)
                   for tipo, x, y in disponibles
                   if abs(self.posicion[0]-x) <= 90 and abs(self.posicion[1]-y) <= 75]
        if not cercanos:
            if disponibles:
                self.pista.config(text="ACÉRCATE A LA VASIJA, CORAZÓN O COFRE Y PULSA E.")
            else:
                self.pista.config(text="AQUÍ YA NO QUEDAN OBJETOS. SIGUE LA PUERTA DORADA.")
            return
        tipo = min(cercanos)[1]
        if tipo == "cofre":
            self.ejecutar(lambda: (juego.intentar_recoger_tesoro(p),
                                  juego.revisar_misiones(p)), "cofre")
            return
        if vasija["corazon"]:
            if self.vida == 5:
                self.pista.config(text="YA TIENES TODOS LOS CORAZONES. PUEDES VOLVER POR ESTE.")
                return
            self.vida = min(5, self.vida + 1)
            vasija["corazon"] = False
            self.cronica.append("Link recogió un corazón del suelo.")
            self.dibujar()
            self.animar_cura()
            self.pista.config(text="RECOGISTE UN CORAZÓN DEL SUELO: +1.")
            return
        self.romper_vasija()

    def romper_vasija(self):
        p = self.partida
        vasija = self.vasijas[p["sala"]]
        if vasija["rota"]:
            return
        vasija["rota"] = True
        premio = vasija["recompensa"]
        if premio == "jarra":
            self.ejecutar(
                lambda: juego.inventario.agregar_objeto(p["mochila"], "Jarra Mágica"),
                "vasija")
            self.cronica.append("Una vasija dejó una Jarra Mágica en la bolsa.")
            self.pista.config(text="¡UNA JARRA MÁGICA! SI TE HIEREN, PULSA C O CURAR.")
        elif premio == "corazon":
            vasija["corazon"] = True
            self.cronica.append("Una vasija dejó un corazón para recoger.")
            self.dibujar()
            self.pista.config(text="¡APARECIÓ UN CORAZÓN! ACÉRCATE Y PULSA E CUANDO TE FALTE VIDA.")
        else:
            mundo.sumar_rupias(p["estado"], 15)
            self.cronica.append("Una vasija dejó 15 rupias.")
            self.dibujar()
            self.pista.config(text="LA VASIJA DEJÓ 15 RUPIAS.")

    def atacar(self, dano=1):
        p = self.partida
        if not p.get("enemigo_pendiente") and not p.get("jefe_pendiente"):
            vasija = self.vasijas.get(p["sala"])
            if (vasija and not vasija["rota"]
                    and abs(self.posicion[0]-vasija["x"]) <= 80
                    and abs(self.posicion[1]-vasija["y"]) <= 75):
                self.romper_vasija()
                return
            self.pista.config(text="LINK EMPUÑA SU ESPADA. NO HAY ENEMIGOS CERCA.")
            return
        if "Espada Minish" not in p["mochila"]:
            self.pista.config(text="NECESITAS LA ESPADA MINISH PARA COMBATIR.")
            return
        if p.get("jefe_pendiente"):
            self.jefe_hp = max(0, self.jefe_hp - dano)
            if self.jefe_hp:
                protegido = self.proteccion > 0
                if protegido:
                    self.proteccion -= 1
                else:
                    self.vida = max(1, self.vida - 1)
                self.pista.config(text=f"LINK GOLPEÓ A VAATI. VAATI CONTRAATACA: "
                                       f"{'LA CAPA TE PROTEGIÓ' if protegido else '-1 CORAZÓN'}. "
                                       f"LE QUEDAN {self.jefe_hp} IMPACTOS.")
                self.dibujar()
                self.animar_espada(jefe=True)
                self.ventana.after(170, lambda: self.animar_respuesta_enemiga(
                    "VAATI", protegido) if p.get("jefe_pendiente") else None)
                return
            p["jefe_pendiente"] = False
            def resolver_jefe():
                resultado = juego.eventos.combate_final(p["mochila"])
                for objeto in resultado["objetos_usados"]:
                    juego.inventario.soltar_objeto(p["mochila"], objeto)
                p["vaati_derrotado"] = resultado["victoria"]
                juego.revisar_misiones(p)
                if p["vaati_derrotado"] and not p.get("final_mostrado"):
                    juego.pantalla_final(p)
            self.ejecutar(resolver_jefe, "enemigo")
            try:
                sigue_abierta = self.ventana.winfo_exists()
            except tk.TclError:          # la ventana se cerró al terminar
                sigue_abierta = False
            if sigue_abierta:
                self.pista.config(text="¡VAATI DERROTADO! EL ELEMENTO DEL VIENTO TE ESPERA.")
                self.animar_espada(jefe=True)
            return
        self.enemigo_hp = max(0, self.enemigo_hp - dano)
        if self.enemigo_hp:
            protegido = self.proteccion > 0
            if protegido:
                self.proteccion -= 1
            else:
                self.vida = max(1, self.vida - 1)
            nombre = self.nombre_enemigo()
            self.pista.config(text=f"LINK GOLPEÓ AL {nombre}. {nombre} CONTRAATACA: "
                                   f"{'LA CAPA TE PROTEGIÓ' if protegido else '-1 CORAZÓN'}. "
                                   f"TE QUEDAN {self.vida} CORAZONES.")
            self.dibujar()
            self.animar_espada()
            self.ventana.after(170, lambda: self.animar_respuesta_enemiga(
                nombre, protegido) if p.get("enemigo_pendiente") else None)
            return
        nombre = self.nombre_enemigo()
        p["enemigo_pendiente"] = False
        self.ejecutar(lambda: (juego.aplicar_evento(
            p, juego.eventos.procesar_siguiente_evento(p["cola"])),
            juego.revisar_misiones(p)), "enemigo")
        self.enemigo_hp = 0
        self.pista.config(text=f"¡{nombre} DERROTADO! EL CAMINO ESTÁ LIBRE.")
        self.animar_espada()

    def usar_objeto(self, indice):
        p = self.partida
        objeto = p["mochila"][indice]
        self.cerrar_menu()
        if objeto in ("Jarra Mágica", "Fragmento de Corazón") and self.vida == 5:
            self.pista.config(text="YA TIENES TODOS LOS CORAZONES. GUARDA EL CURATIVO.")
            return
        if "Boomerang" in objeto and not (
                p.get("enemigo_pendiente") or p.get("jefe_pendiente")):
            self.pista.config(text="USA EL BOOMERANG CUANDO HAYA UN ENEMIGO.")
            return
        lectura = juego.leer_opcion_numerica
        def seleccionar(mensaje, minimo, maximo):
            juego.leer_opcion_numerica = lectura
            return indice + 1
        try:
            juego.leer_opcion_numerica = seleccionar
            self.ejecutar(lambda: juego.accion_usar_objeto(p), "usar")
        finally:
            juego.leer_opcion_numerica = lectura
        if objeto in ("Jarra Mágica", "Fragmento de Corazón"):
            self.vida = min(5, self.vida + 3)
            self.ejecutar(lambda: juego.inventario.soltar_objeto(p["mochila"], objeto), "usar")
            self.pista.config(text=f"{objeto.upper()}: RECUPERASTE CORAZONES.")
        elif "Boomerang" in objeto and (p.get("enemigo_pendiente") or p.get("jefe_pendiente")):
            self.atacar(dano=2)
        elif "Brazalete" in objeto and (p.get("enemigo_pendiente") or p.get("jefe_pendiente")):
            self.atacar(dano=2)
        elif "Pluma" in objeto or "Botas de Pegaso" in objeto:
            self.impulso = 18 if "Pluma" in objeto else 36
            self.pista.config(text=f"{objeto.upper()}: LINK CAMINA MÁS RÁPIDO.")
        elif "Capa" in objeto:
            self.proteccion = 3
            self.pista.config(text="CAPA DE ROC: BLOQUEA LOS PRÓXIMOS TRES GOLPES.")
        elif "Bastón" in objeto:
            self.pista.config(text="BASTÓN DE PACCI: EL MAPA REVELA LAS RUTAS. PULSA M.")
            self.mostrar_codigo("ruta")
        elif "Espada" in objeto and (p.get("enemigo_pendiente") or p.get("jefe_pendiente")):
            self.atacar()
        elif "Llave" in objeto:
            self.pista.config(text="LA LLAVE DEL JEFE TE GUÍA. REÚNE LOS TESOROS PARA ABRIR SU PUERTA.")
        elif "Elemento del Viento" in objeto:
            self.vida = 5
            self.pista.config(text="EL ELEMENTO DEL VIENTO RESTAURA TUS CORAZONES.")
        else:
            self.pista.config(text=f"HAS USADO {objeto.upper()}.")
        self.dibujar()
        if objeto in ("Jarra Mágica", "Fragmento de Corazón", "Elemento del Viento"):
            self.animar_cura()

    def cerrar(self):
        if self.partida and not self.partida.get("terminada"):
            self.ejecutar(lambda: juego.accion_salir(self.partida))
        try:
            if self.ventana.winfo_exists():
                self.ventana.destroy()
        except tk.TclError:
            pass

    def iniciar(self):
        self.ventana.mainloop()


if __name__ == "__main__":
    PalacioVisual(juego.leer_semilla(sys.argv)).iniciar()
