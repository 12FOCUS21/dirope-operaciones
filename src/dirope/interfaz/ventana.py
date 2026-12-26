"""Inicio, navegación global y acceso a los asistentes de resolución."""

import logging
from dataclasses import asdict
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from ..historial import Historial, carpeta_local
from ..preferencias import Preferencias, TEMAS
from ..diagnostico import informacion_entorno
from ..banco import generar_banco
from ..modulos import MODULOS
from ..modulos.campos import MODOS
from ..practica_inicial import casos_complementarios, casos_practica
from ..calidad_datos import casos_calidad
from .asistente import Panel, pagina_desplazable
from .temas import actualizar_controles, vincular_colores
from .componentes import (
    BORDE,
    DESCRIPCIONES,
    NOCHE,
    SUPERFICIE,
    TransicionPaginas,
    configurar_estilos,
    habilitar_desplazamiento,
    mostrar_informe,
)
from .iconos import vincular_icono
from .opciones import MenuRedondeado, SelectorRedondeado, cerrar_opciones
from .redondeado import SuperficieCanvas
from .tokens import ALTURAS
from .fondos import FondoAmbiental


MODULOS_POR_CLAVE = {modulo.clave: modulo for modulo in MODULOS}


def ejecutar(carpeta=None):
    """Reconstruye Tk al refrescar, sin llevar controles ni eventos de una sesión a otra."""
    sesion = None
    while True:
        app = Aplicacion(carpeta, sesion=sesion)
        app.mainloop()
        sesion = app.reinicio
        if sesion is None:
            return
        app.destroy()


class Aplicacion(tk.Tk):
    """Coordina la pantalla de inicio, los módulos y la biblioteca de ejercicios."""

    def __init__(self, carpeta=None, *, sesion=None):
        super().__init__()
        self.reinicio = None
        self.title("DIROPE Calc | Dirección de Operaciones")
        ancho, alto = (
            min(1400, self.winfo_screenwidth() - 60),
            min(940, self.winfo_screenheight() - 90),
        )
        self.geometry(sesion["geometria"] if sesion else f"{ancho}x{alto}")
        self.minsize(min(960, ancho), min(580, alto))
        self.historial = Historial(carpeta or carpeta_local())
        self.preferencias = Preferencias(self.historial.carpeta)
        self.nombre_tema = sesion["tema"] if sesion else self.preferencias.leer_tema()
        self.tema = tk.StringVar(value=self.nombre_tema)
        configurar_estilos(self)
        self.decimales = tk.IntVar(value=sesion["decimales"] if sesion else 6)
        self.movimiento = tk.BooleanVar(value=sesion["movimiento"] if sesion else False)
        self.activo = None
        self._paneles = {}
        self.botones_nav = {}
        self.cabecera = SuperficieCanvas(self, "cabecera", ALTURAS["cabecera"])
        self.cabecera.pack(fill="x")
        identidad = ttk.Frame(self.cabecera, style="Header.TFrame")
        self.cabecera.create_window(24, ALTURAS["cabecera"] // 2, window=identidad, anchor="w")
        marca = ttk.Label(
            identidad, text="  DIROPE Calc", compound="left", style="HeaderTitle.TLabel"
        )
        vincular_icono(marca, "un_factor", "acento")
        marca.pack(side="left")
        ttk.Label(identidad, text="Operaciones", style="HeaderMuted.TLabel").pack(
            side="left", padx=16
        )
        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill="both", expand=True)
        lateral = self.lateral = tk.Frame(cuerpo, background=NOCHE, width=168)
        vincular_colores(lateral, background="noche")
        lateral.pack_propagate(False)
        for clave, etiqueta in (
            (None, "Inicio"),
            ("un_factor", "Un factor"),
            ("multifactor", "Multifactor"),
            ("capacidad", "Capacidad y\npersonal"),
            ("calidad", "Gestión de\ncalidad"),
        ):
            boton = ttk.Button(
                lateral,
                text=etiqueta,
                compound="left",
                style="Nav.TButton",
                command=lambda c=clave: self.mostrar(c),
            )
            vincular_icono(boton, clave, "lateral", 20)
            boton.pack(fill="x", padx=10, pady=4)
            self.botones_nav[clave] = boton
        zona = FondoAmbiental(cuerpo)
        zona.pack(fill="both", expand=True)
        self.zona = zona
        ajustes = ttk.Frame(self.cabecera, style="Header.TFrame")
        controles = self.cabecera.create_window(
            0, ALTURAS["cabecera"] // 2, window=ajustes, anchor="e"
        )
        self.cabecera.bind(
            "<Configure>",
            lambda e: self.cabecera.coords(controles, e.width - 24, ALTURAS["cabecera"] // 2),
            add="+",
        )
        ttk.Label(ajustes, text="Tema", style="HeaderMuted.TLabel").pack(side="left", padx=(0, 6))
        self.selector_tema = SelectorRedondeado(
            ajustes,
            textvariable=self.tema,
            values=TEMAS,
            state="readonly",
            width=8,
            style="Header.TCombobox",
        )
        self.selector_tema.pack(side="left", padx=(0, 16))
        self.selector_tema.bind("<<ComboboxSelected>>", self.cambiar_tema)
        ttk.Label(ajustes, text="Decimales", style="HeaderMuted.TLabel").pack(
            side="left", padx=(0, 6)
        )
        selector = SelectorRedondeado(
            ajustes,
            textvariable=self.decimales,
            state="readonly",
            values=list(range(9)),
            width=3,
            style="Header.TCombobox",
        )
        selector.pack(side="left")
        selector.bind("<<ComboboxSelected>>", lambda e: self.actualizar_formato())

        def alternar_animacion():
            self.movimiento.set(not self.movimiento.get())
            self.cambiar_movimiento()

        menu_ajustes = MenuRedondeado(
            ajustes,
            "Ajustes",
            lambda: [
                (
                    "Desactivar animación" if self.movimiento.get() else "Activar animación",
                    alternar_animacion,
                ),
                ("Información y diagnóstico", self.mostrar_diagnostico),
            ],
            style="HeaderMenu.TButton",
        )
        menu_ajustes.pack(side="left", padx=(12, 0))
        self.boton_refrescar = ttk.Button(
            ajustes,
            text="Refrescar aplicación",
            style="HeaderMenu.TButton",
            command=self.refrescar_app,
        )
        self.boton_refrescar.pack(side="left", padx=(8, 0))
        self.contenido = TransicionPaginas(zona, self.movimiento)
        self.contenido.pack(fill="both", expand=True)
        self.inicio = self.construir_inicio()
        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.bind("<Return>", self.avanzar_activo)
        self.bind("<Alt-Home>", lambda e: self.mostrar(None))
        self.bind_all("<Control-r>", self.refrescar_app)
        if sesion:
            for clave, estado in sesion["paneles"].items():
                self.panel(clave).restaurar_sesion(estado)
        self.mostrar(sesion["activo"] if sesion else None)

    def panel(self, clave):
        """Crea el módulo la primera vez y conserva sus controles al volver."""
        if clave not in self._paneles:
            self._paneles[clave] = Panel(
                self.contenido, MODULOS_POR_CLAVE[clave], self.decimales, self.movimiento
            )
        return self._paneles[clave]

    @property
    def paneles(self):
        """Acceso a todos los módulos para las comprobaciones de interfaz."""
        return [self.panel(modulo.clave) for modulo in MODULOS]

    def refrescar_app(self, evento=None):
        """Solicita recrear la interfaz sin guardar ni descartar entradas en edición."""
        if self.reinicio is not None:
            return "break"
        cerrar_opciones(self)
        try:
            paneles = {clave: panel.estado_sesion() for clave, panel in self._paneles.items()}
            self.reinicio = dict(
                paneles=paneles,
                activo=self.activo,
                geometria=self.geometry(),
                tema=self.nombre_tema,
                decimales=self.decimales.get(),
                movimiento=self.movimiento.get(),
            )
        except (tk.TclError, ValueError, KeyError):
            logging.exception("No se pudo conservar la sesión para refrescar DIROPE Calc")
            messagebox.showwarning(
                "No se pudo refrescar",
                "No se pudo conservar la sesión. Se dejó la aplicación abierta. "
                "Los cálculos guardados siguen en tu biblioteca.",
                parent=self,
            )
        else:
            self.quit()
        return "break"

    def construir_inicio(self):
        contenedor, pagina, lienzo = pagina_desplazable(self.contenido)
        pagina.configure(padding=(28, 24, 28, 24))
        bienvenida = ttk.Frame(pagina, style="Welcome.TFrame", padding=(24, 18))
        bienvenida.pack(fill="x", pady=(0, 20))
        ttk.Label(
            bienvenida, text="DIROPE  /  ANÁLISIS DE OPERACIONES", style="WelcomeTag.TLabel"
        ).pack(anchor="w")
        ttk.Label(bienvenida, text="De los datos a la decisión", style="WelcomeTitle.TLabel").pack(
            anchor="w", pady=(5, 6)
        )
        guia = ttk.Label(
            bienvenida,
            text="Analiza productividad, planifica recursos e investiga la calidad. "
            "Cada resultado incluye sus datos, fórmulas e interpretación.",
            style="Welcome.TLabel",
            wraplength=700,
            width=1,
        )
        guia.pack(fill="x")
        guia.bind("<Configure>", lambda e: Panel.ajustar_ayuda(e, guia), add="+")
        ttk.Label(
            bienvenida,
            text="4 módulos  ·  15 métodos  ·  Biblioteca local  ·  Informes exportables",
            style="WelcomeTag.TLabel",
        ).pack(anchor="w", pady=(12, 0))
        encabezado = ttk.Frame(pagina)
        encabezado.pack(fill="x", pady=(0, 16))
        ttk.Button(
            encabezado, text="Mi biblioteca", style="Primary.TButton", command=self.administrar
        ).pack(side="right")
        ttk.Button(encabezado, text="Banco de práctica", command=self.abrir_banco).pack(
            side="right", padx=10
        )
        ttk.Label(encabezado, text="Nuevo cálculo", style="Title.TLabel").pack(side="left")
        tarjetas = ttk.Frame(pagina)
        tarjetas.pack(fill="x", pady=(0, 20))
        detalles = {
            "un_factor": "Compara escenarios, calcula recursos y analiza la producción conforme.",
            "multifactor": "Relaciona producción y costos. Compara alternativas y valor por calidad.",
            "capacidad": "Convierte una meta de producción en horas y personal necesario.",
            "calidad": "Prioriza causas, organiza hipótesis y analiza el control y la capacidad del proceso.",
        }
        for indice, (clave, nombre) in enumerate(
            (
                ("un_factor", "Un factor"),
                ("multifactor", "Multifactor"),
                ("capacidad", "Capacidad y personal"),
                ("calidad", "Gestión de calidad"),
            )
        ):
            tarjeta = ttk.Frame(tarjetas, style="Panel.TFrame", padding=(16, 14))
            tarjeta.grid(
                row=indice // 2, column=indice % 2, sticky="nsew", padx=(0, 12), pady=(0, 10)
            )
            tarjetas.columnconfigure(indice % 2, weight=1, uniform="tarjetas")
            ttk.Label(
                tarjeta,
                text=f"0{indice + 1}  /  {len(MODOS[clave])} MÉTODOS",
                style="CardTag.TLabel",
            ).pack(anchor="w", pady=(0, 8))
            descripcion = ttk.Label(
                tarjeta,
                text=DESCRIPCIONES[clave][1],
                style="CardSection.TLabel",
                compound="left",
                anchor="w",
            )
            vincular_icono(descripcion, clave, "acento", 22)
            descripcion.pack(fill="x", pady=(0, 8))
            detalle = ttk.Label(
                tarjeta,
                text=detalles[clave],
                style="CardMuted.TLabel",
                width=1,
                wraplength=340,
                justify="left",
            )
            detalle.pack(fill="x", pady=(0, 14))
            detalle.bind("<Configure>", lambda e, c=detalle: Panel.ajustar_ayuda(e, c), add="+")
            ttk.Button(
                tarjeta, text=nombre, style="Card.TButton", command=lambda c=clave: self.mostrar(c)
            ).pack(fill="x", side="bottom")
        self.botones_practica = self.construir_lista_casos(
            pagina,
            "Práctica del curso",
            "Abre un ejercicio para editar una copia. El número entre paréntesis corresponde al libro.",
            casos_practica(),
        )
        self.botones_complementarios = self.construir_lista_casos(
            pagina,
            "Ejercicios complementarios",
            "Practica con otros casos. El ejercicio 8 se divide en dos partes.",
            casos_complementarios(),
        )
        self.botones_calidad = self.construir_lista_casos(
            pagina,
            "Ejemplos de gestión de calidad",
            "13 casos editables con diagramas, tablas y procedimiento. Aporte del compañero adaptado a DIROPE.",
            casos_calidad(),
        )
        bloque = ttk.Frame(pagina, style="Panel.TFrame", padding=16)
        bloque.pack(fill="x")
        ttk.Label(bloque, text="Ejercicios recientes", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            bloque,
            text="Al desarrollar o ver resultados, los cambios se guardan en este equipo.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(4, 0))
        self.recientes = ttk.Frame(bloque, style="Card.TFrame")
        self.recientes.pack(fill="x", pady=(8, 0))
        self.lienzo_inicio = lienzo
        habilitar_desplazamiento(contenedor, lienzo)
        return contenedor

    def construir_lista_casos(self, pagina, titulo, descripcion, casos):
        bloque = ttk.Frame(pagina, style="Panel.TFrame", padding=(16, 12))
        bloque.pack(fill="x", pady=(0, 18))
        encabezado = ttk.Label(bloque, text=titulo, style="CardTitle.TLabel")
        encabezado.grid(row=0, column=0, columnspan=3, sticky="w")
        ayuda = ttk.Label(
            bloque,
            text=descripcion,
            style="CardMuted.TLabel",
            wraplength=650,
            width=1,
        )
        ayuda.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(4, 8))
        botones = []
        for indice, caso in enumerate(casos):
            boton = ttk.Button(
                bloque,
                text=caso["etiqueta"],
                style="Card.TButton",
                command=lambda caso=caso: self.abrir_practica(caso),
            )
            boton.grid(
                row=2 + indice // 3, column=indice % 3, sticky="ew", padx=(0, 6), pady=(0, 6)
            )
            botones.append(boton)
        for columna in range(3):
            bloque.columnconfigure(columna, weight=1, uniform="casos")
        columnas_actuales = None

        def distribuir(evento):
            nonlocal columnas_actuales
            disponible = max(1, evento.width - 32)
            if int(ayuda.cget("wraplength")) != disponible:
                ayuda.configure(wraplength=disponible)
            ancho_boton = max((b.winfo_reqwidth() + 6 for b in botones), default=1)
            columnas = min(3, max(1, disponible // ancho_boton))
            if columnas == columnas_actuales:
                return
            columnas_actuales = columnas
            for columna in range(3):
                bloque.columnconfigure(
                    columna,
                    weight=int(columna < columnas),
                    uniform="casos" if columna < columnas else "",
                )
            encabezado.grid_configure(columnspan=columnas)
            ayuda.grid_configure(columnspan=columnas)
            for indice, boton in enumerate(botones):
                boton.grid_configure(row=2 + indice // columnas, column=indice % columnas)

        bloque.bind("<Configure>", distribuir, add="+")
        return botones

    def abrir_ejemplo(self, clave, nombre):
        panel = self.panel(clave)
        if panel.confirmar_reemplazo():
            panel.ejemplo.set(nombre)
            panel.cargar_ejemplo(confirmar=False)
            self.mostrar(clave)

    def abrir_practica(self, caso):
        panel = self.panel(caso["modulo"])
        if not panel.confirmar_reemplazo():
            return False
        panel.cargar_datos(caso["nombre"], caso["enunciado"], caso["datos"])
        self.mostrar(caso["modulo"])
        return True

    def mostrar(self, clave):
        """Abre el módulo indicado o vuelve a Inicio si la clave es None."""
        cerrar_opciones(self)
        anterior = self.activo
        self.activo = clave
        for identificador in dict.fromkeys((anterior, clave)):
            boton = self.botones_nav[identificador]
            boton.configure(style="NavActive.TButton" if identificador == clave else "Nav.TButton")
            vincular_icono(
                boton, identificador, "blanco" if identificador == clave else "lateral", 20
            )
        if (panel := self._paneles.get(anterior)) is not None:
            panel.grafico.cancelar()
            panel.transicion.cancelar()
        if clave is None:
            self.lateral.pack_forget()
            self.refrescar_historial()
            self.contenido.mostrar(self.inicio)
        else:
            if not self.lateral.winfo_manager():
                self.lateral.pack(side="left", fill="y", before=self.zona)
            panel = self.panel(clave)
            self.contenido.mostrar(panel)
            panel.mostrar_etapa(panel.etapa)

    def listar_calculos(self, busqueda="", modulo=""):
        try:
            return self.historial.listar(busqueda, modulo)
        except OSError:
            return [], 1

    def refrescar_historial(self):
        for hijo in self.recientes.winfo_children():
            hijo.destroy()
        registros, errores = self.listar_calculos()
        if not registros:
            ttk.Label(
                self.recientes, text="Todavía no hay cálculos guardados.", style="CardMuted.TLabel"
            ).pack(anchor="w", pady=4)
        for registro in registros[:3]:
            fila = ttk.Frame(self.recientes, style="Exercise.TFrame", padding=(14, 10))
            fila.pack(fill="x", pady=5)
            modulo = next(
                (m.nombre for m in MODULOS if m.clave == registro["modulo"]), registro["modulo"]
            )
            fecha = (
                datetime.fromisoformat(registro["modificado"])
                .astimezone()
                .strftime("%d/%m/%Y %H:%M")
            )
            ttk.Button(
                fila,
                text="Continuar",
                style="Exercise.TButton",
                command=lambda r=registro: self.abrir_guardado(r["id"]),
            ).pack(side="right", padx=(10, 0))
            texto = ttk.Frame(fila, style="Data.TFrame")
            texto.pack(side="left", fill="x", expand=True)
            nombre = ttk.Label(
                texto, text=registro["nombre"], style="DataValue.TLabel", wraplength=420
            )
            nombre.pack(anchor="w")
            detalle = ttk.Label(
                texto, text=f"{modulo} · {fecha}", style="DataKey.TLabel", wraplength=420
            )
            detalle.pack(anchor="w", pady=(3, 0))

            def ajustar(evento, etiquetas=(nombre, detalle)):
                for control in etiquetas:
                    ancho = max(80, evento.width - 2)
                    if int(control.cget("wraplength")) != ancho:
                        control.configure(wraplength=ancho)

            texto.bind("<Configure>", ajustar)
        if errores:
            ttk.Label(
                self.recientes,
                text="Algunos cálculos guardados no se pudieron leer.",
                style="CardMuted.TLabel",
            ).pack(anchor="w")
        habilitar_desplazamiento(self.recientes, self.lienzo_inicio)

    def administrar(self):
        ventana = tk.Toplevel(self)
        vincular_colores(ventana, background="fondo")
        ventana.title("Mi biblioteca de ejercicios")
        ventana.transient(self)
        ventana.geometry("850x480")
        ventana.minsize(660, 380)
        filtros = ttk.Frame(ventana, padding=(14, 14, 14, 0))
        filtros.pack(fill="x")
        busqueda = tk.StringVar()
        tipo = tk.StringVar(value="Todos")
        ttk.Label(filtros, text="Buscar").pack(side="left")
        campo_busqueda = ttk.Entry(filtros, textvariable=busqueda)
        campo_busqueda.pack(side="left", fill="x", expand=True, padx=8)
        tipos = {"Todos": "", **{m.nombre: m.clave for m in MODULOS}}
        SelectorRedondeado(
            filtros, textvariable=tipo, values=list(tipos), state="readonly", width=24
        ).pack(side="left")
        ttk.Label(
            ventana,
            text=f"Almacenamiento local: {self.historial.carpeta}",
            style="Muted.TLabel",
            wraplength=780,
        ).pack(fill="x", padx=14, pady=(8, 0))
        marco = ttk.Frame(ventana, padding=14)
        marco.pack(fill="both", expand=True)
        lista = ttk.Treeview(
            marco, columns=("nombre", "modo", "fecha"), show="headings", selectmode="browse"
        )
        for campo, etiqueta in (("nombre", "Ejercicio"), ("modo", "Tipo"), ("fecha", "Modificado")):
            lista.heading(campo, text=etiqueta)
            lista.column(campo, width=230 if campo != "fecha" else 145, minwidth=90)
        barra = ttk.Scrollbar(marco, orient="vertical", command=lista.yview)
        lista.configure(yscrollcommand=barra.set)
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(0, weight=1)
        lista.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")
        aviso = ttk.Label(marco, style="Muted.TLabel")
        aviso.grid(row=1, column=0, sticky="w")
        acciones = ttk.Frame(marco)
        acciones.grid(row=2, column=0, sticky="w", pady=(8, 0))

        indice = []
        errores = 0

        def filtrar(*_):
            termino = busqueda.get().strip().casefold()
            modulo = tipos[tipo.get()]
            filas = lista.get_children()
            if filas:
                lista.delete(*filas)
            for r, texto in indice:
                if (modulo and r["modulo"] != modulo) or termino not in texto:
                    continue
                fecha = (
                    datetime.fromisoformat(r["modificado"]).astimezone().strftime("%d/%m/%Y %H:%M")
                )
                lista.insert(
                    "", "end", iid=r["id"], values=(r["nombre"], r["datos"].get("modo", ""), fecha)
                )
            total = len(lista.get_children())
            if not total:
                resumen = (
                    "Sin coincidencias. Prueba con otro filtro." if indice else "Biblioteca vacía."
                )
            else:
                resumen = "1 ejercicio" if total == 1 else f"{total} ejercicios"
            if errores:
                resumen += f" · Archivos que no se pudieron leer: {errores}"
            aviso.configure(text=resumen)

        def actualizar():
            nonlocal indice, errores
            registros, errores = self.listar_calculos()
            indice = [(r, self.historial.texto_busqueda(r)) for r in registros]
            filtrar()

        def ver_informe():
            if not lista.selection():
                return
            try:
                registro = self.historial.abrir(lista.selection()[0])
            except (OSError, ValueError) as error:
                messagebox.showerror("No se pudo leer", str(error), parent=ventana)
                return
            informe = (registro.get("resolucion") or {}).get("informe")
            if not informe:
                messagebox.showinfo(
                    "Ejercicio antiguo",
                    "Abre el ejercicio una vez para guardar su resolución completa.",
                    parent=ventana,
                )
                return
            mostrar_informe(ventana, "Resolución guardada · " + registro["nombre"], informe)

        def abrir():
            if lista.selection() and self.abrir_guardado(lista.selection()[0], ventana):
                ventana.destroy()

        def eliminar():
            if lista.selection() and messagebox.askyesno(
                "Eliminar cálculo", "¿Eliminar el cálculo seleccionado?", parent=ventana
            ):
                identificador = lista.selection()[0]
                try:
                    self.historial.eliminar(identificador)
                except (OSError, ValueError) as error:
                    messagebox.showerror("No se pudo eliminar", str(error), parent=ventana)
                    return
                for panel in self._paneles.values():
                    if panel.identificador == identificador:
                        panel.identificador = None
                        panel.borrador = True
                    for modo, estado in list(panel.borradores_modo.items()):
                        if estado[3] == identificador:
                            panel.borradores_modo[modo] = (*estado[:3], None, True)
                actualizar()
                self.refrescar_historial()

        ttk.Button(acciones, text="Abrir cálculo", command=abrir).pack(side="left")
        ttk.Button(acciones, text="Ver resolución guardada", command=ver_informe).pack(
            side="left", padx=8
        )
        ttk.Button(acciones, text="×  Eliminar", style="Danger.TButton", command=eliminar).pack(
            side="left", padx=8
        )
        lista.bind("<Double-1>", lambda _: abrir())
        lista.bind("<Return>", lambda _: abrir())
        ttk.Button(filtros, text="Actualizar", command=actualizar).pack(side="left", padx=(8, 0))
        busqueda.trace_add("write", filtrar)
        tipo.trace_add("write", filtrar)

        def abrir_coincidencia(_):
            filas = lista.get_children()
            if filas:
                lista.selection_set(filas[0])
                abrir()
            return "break"

        campo_busqueda.bind("<Return>", abrir_coincidencia)
        ventana.bind("<Escape>", lambda _: ventana.destroy())
        campo_busqueda.focus_set()
        actualizar()
        return ventana

    def abrir_banco(self):
        ventana = tk.Toplevel(self)
        vincular_colores(ventana, background="fondo")
        ventana.title("Banco de práctica · 100 ejercicios por método")
        ventana.geometry("900x500")
        ventana.minsize(660, 380)
        casos = generar_banco()
        marco = ttk.Frame(ventana, padding=16)
        marco.pack(fill="both", expand=True)
        ttk.Label(
            marco, text="1 000 ejercicios sintéticos · 100 por método", style="Subtitle.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            marco,
            text="Se guardan en tu biblioteca solo cuando los desarrollas. No reemplazan tus ejercicios.",
            style="Muted.TLabel",
            wraplength=800,
        ).pack(anchor="w", pady=(6, 12))
        filtro = tk.StringVar(value="Todos")
        modos = ["Todos", *dict.fromkeys(c["datos"]["modo"] for c in casos)]
        selector = SelectorRedondeado(marco, textvariable=filtro, values=modos, state="readonly")
        selector.pack(fill="x", pady=(0, 12))
        zona = ttk.Frame(marco)
        zona.pack(fill="both", expand=True)
        lista = ttk.Treeview(zona, columns=("caso", "modulo"), show="headings", selectmode="browse")
        lista.heading("caso", text="Ejercicio")
        lista.heading("modulo", text="Herramienta")
        lista.column("caso", width=530, minwidth=250)
        lista.column("modulo", width=200, minwidth=120)
        barra = ttk.Scrollbar(zona, command=lista.yview)
        barra.pack(side="right", fill="y")
        lista.configure(yscrollcommand=barra.set)
        lista.pack(fill="both", expand=True)

        def filtrar(*_):
            lista.delete(*lista.get_children())
            for indice, caso in enumerate(casos):
                if filtro.get() == "Todos" or caso["datos"]["modo"] == filtro.get():
                    modulo = next(m.nombre for m in MODULOS if m.clave == caso["modulo"])
                    lista.insert("", "end", iid=str(indice), values=(caso["nombre"], modulo))

        def abrir():
            if not lista.selection():
                return
            caso = casos[int(lista.selection()[0])]
            panel = self.panel(caso["modulo"])
            if panel.confirmar_reemplazo(ventana):
                panel.cargar_datos(caso["nombre"], caso["enunciado"], caso["datos"])
                self.mostrar(caso["modulo"])
                ventana.destroy()

        ttk.Button(marco, text="Abrir ejercicio para resolver", command=abrir).pack(
            anchor="e", pady=(12, 0)
        )
        lista.bind("<Double-1>", lambda _: abrir())
        lista.bind("<Return>", lambda _: abrir())
        filtro.trace_add("write", filtrar)
        filtrar()
        return ventana

    def abrir_guardado(self, identificador, padre=None):
        try:
            registro = self.historial.abrir(identificador)
            modulo = MODULOS_POR_CLAVE.get(registro["modulo"])
            datos = registro["datos"]
            if modulo is None:
                raise ValueError("El cálculo guardado usa un módulo desconocido.")
            panel = self.panel(modulo.clave)
            if datos.get("modo") not in panel.modos:
                raise ValueError("El cálculo guardado usa un modo desconocido.")
            filas = datos.get("insumos", [])
            if (
                any(not isinstance(datos.get(clave), str) for clave in panel.modos[datos["modo"]])
                or not isinstance(filas, list)
                or any(
                    not isinstance(fila, dict)
                    or any(
                        not isinstance(valor, bool if clave == "es_laboral" else str)
                        for clave, valor in fila.items()
                    )
                    for fila in filas
                )
                or (
                    (panel.modulo.tabla_insumos or panel.editor_calidad is not None)
                    and "insumos" not in datos
                )
            ):
                raise ValueError("El cálculo guardado contiene entradas dañadas.")
        except (OSError, ValueError, TypeError, RecursionError) as error:
            messagebox.showerror("No se pudo abrir el cálculo", str(error), parent=padre or self)
            return False
        if not panel.confirmar_reemplazo(padre):
            return False
        panel.cargar_datos(registro["nombre"], registro["enunciado"], datos, identificador)
        self.mostrar(panel.modulo.clave)
        panel.ver_resultado()
        return True

    def guardar_calculo(self, panel, *, copia=False):
        """Guarda datos e informe juntos. Solo quita la marca de borrador al terminar."""
        if panel.resultado is None or panel.etapa not in (3, 4):
            return False
        try:
            registro = self.historial.guardar(
                panel.modulo.clave,
                panel.titulo.get().strip() or panel.objetivo.get(),
                panel.texto_enunciado(),
                panel.recoger_datos(),
                None if copia else panel.identificador,
                resolucion={
                    "resultado": asdict(panel.resultado),
                    "informe": panel.informe_completo(),
                    "decimales": self.decimales.get(),
                },
            )
        except (OSError, ValueError, TypeError) as error:
            panel.estado.set(f"No se pudo guardar el cálculo. {error}")
            return False
        panel.identificador = registro["id"]
        panel.borrador = False
        panel.estado.set(
            "Ejercicio guardado en tu biblioteca local."
            if not copia
            else "Copia guardada como otro ejercicio."
        )
        return True

    def abrir_demo(self):
        self.abrir_ejemplo("un_factor", next(iter(MODULOS_POR_CLAVE["un_factor"].ejemplos)))

    def cerrar(self):
        if any(panel.tiene_borradores for panel in self._paneles.values()):
            if not messagebox.askyesno(
                "Cerrar DIROPE Calc",
                "¿Cerrar y descartar los cálculos de esta sesión?",
                parent=self,
            ):
                return
        self.destroy()

    def destroy(self):
        # Cancelar las vistas diferidas antes de destruir sus controles.
        for tarea in self.tk.call("after", "info"):
            self.tk.call("after", "cancel", tarea)
        super().destroy()

    def cambiar_movimiento(self):
        self.contenido.cancelar()
        for panel in self._paneles.values():
            panel.transicion.cancelar()
            panel.grafico.cancelar()
            panel.grafico.dibujar()

    def cambiar_tema(self, evento=None):
        tema = self.tema.get()
        if tema not in TEMAS:
            self.tema.set(self.nombre_tema)
            return False
        if tema == self.nombre_tema and self.preferencias.leer_tema() == tema:
            return True
        self.nombre_tema = tema
        configurar_estilos(self)
        actualizar_controles(self)
        try:
            self.preferencias.guardar_tema(tema)
        except OSError:
            messagebox.showwarning(
                "Preferencia no guardada",
                "El tema se aplicó, pero no se pudo guardar la preferencia para el próximo inicio.",
                parent=self,
            )
            return False
        return True

    def avanzar_activo(self, evento=None):
        foco = self.focus_get()
        if isinstance(foco, ttk.Button):
            foco.invoke()
            return "break"
        if self.activo is None or isinstance(foco, (ttk.Combobox, ttk.Checkbutton, tk.Text)):
            return None
        self.panel(self.activo).avanzar()
        return "break"

    def actualizar_formato(self):
        for panel in self._paneles.values():
            for registro in panel.filas:
                panel.actualizar_costo(registro)
            if panel.actualizar_vista is None:
                panel.actualizar_vista = panel.after_idle(panel.previsualizar)
            panel.renderizar()

    def report_callback_exception(self, tipo, valor, traza):
        panel = getattr(self, "_paneles", {}).get(getattr(self, "activo", None))
        logging.error(
            "Error inesperado en la interfaz (módulo=%s, método=%s, etapa=%s, tema=%s)",
            getattr(self, "activo", None),
            getattr(panel, "modo_actual", None),
            getattr(panel, "etapa", None),
            getattr(self, "nombre_tema", None),
            exc_info=(tipo, valor, traza),
        )
        if getattr(self, "aviso_error_abierto", False):
            return
        logging.error(
            "Entorno del error:\n%s",
            informacion_entorno(self, carpeta_datos=self.historial.carpeta),
        )
        self.aviso_error_abierto = True
        try:
            cerrar_opciones(self)
            refrescar = messagebox.askyesno(
                "No se pudo completar la operación",
                "Ocurrió un error inesperado. No es un aviso de validación de datos.\n\n"
                f"Detalle técnico: {tipo.__name__}: {valor}\n\n"
                f"Registro: {carpeta_local() / 'registro.log'}\n\n"
                "Puedes copiar el diagnóstico en Ajustes → Información y diagnóstico.\n\n"
                "¿Refrescar la aplicación conservando los datos y borradores?",
                icon="error",
                parent=self,
            )
            if refrescar:
                self.refrescar_app()
        finally:
            self.aviso_error_abierto = False

    def mostrar_diagnostico(self):
        informe = informacion_entorno(self, carpeta_datos=self.historial.carpeta)

        def copiar():
            self.clipboard_clear()
            self.clipboard_append(informe)

        return mostrar_informe(self, "Información y diagnóstico", informe, copiar)
