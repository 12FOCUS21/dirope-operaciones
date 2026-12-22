"""Tabla editable y gráficos de calidad usando únicamente controles locales de Tk."""

import tkinter as tk
from tkinter import ttk

from ..calidad_datos import COLUMNAS
from ..graficos import componer_grafico
from ..informe import celda_tabla
from .componentes import habilitar_desplazamiento
from .temas import paleta, vincular_colores


class EditorCalidad(ttk.Frame):
    def __init__(self, padre, modificado, lienzo):
        super().__init__(padre, style="Panel.TFrame", padding=16)
        self.modificado, self.lienzo = modificado, lienzo
        self.modo = None
        self.filas = []
        self.columnas = ()
        self.aviso = ttk.Label(self, style="InputError.TLabel", wraplength=550)
        self.cabecera = ttk.Frame(self, style="Card.TFrame")
        self.cabecera.pack(fill="x")
        ttk.Label(self.cabecera, text="Observaciones", style="CardTitle.TLabel").pack(side="left")
        ttk.Button(self.cabecera, text="+ Añadir fila", command=self.agregar).pack(side="right")
        self.tabla = ttk.Frame(self, style="Card.TFrame")
        self.tabla.pack(fill="x", pady=(10, 0))

    def configurar(self, modo):
        if modo != self.modo:
            self.cargar(modo, [])

    def cargar(self, modo, filas):
        self.modo, self.columnas = modo, COLUMNAS[modo]
        for hijo in self.tabla.winfo_children():
            hijo.destroy()
        self.filas.clear()
        self.aviso.pack_forget()
        if not self.columnas:
            self.pack_forget()
            return
        self.pack(fill="x", pady=(12, 0))
        for i, (_, etiqueta, _, ayuda) in enumerate(self.columnas):
            marco = ttk.Frame(self.tabla, style="Card.TFrame")
            marco.grid(row=0, column=i, sticky="ew", padx=(0, 8))
            ttk.Label(marco, text=etiqueta, style="CardSection.TLabel").pack(anchor="w")
            guia = ttk.Label(marco, text=ayuda, style="InputHint.TLabel", wraplength=230)
            guia.pack(fill="x", pady=(4, 8))
            marco.bind(
                "<Configure>", lambda e, c=guia: c.configure(wraplength=max(80, e.width - 8))
            )
            self.tabla.columnconfigure(i, weight=1, uniform="calidad")
        for fila in filas or [{}]:
            self.agregar(fila, avisar=False)
        habilitar_desplazamiento(self, self.lienzo)

    def agregar(self, valores=None, *, avisar=True):
        valores = valores or {}
        variables, controles = {}, {}
        for clave, _, _, _ in self.columnas:
            variable = tk.StringVar(value=str(valores.get(clave, "")))
            entrada = ttk.Entry(self.tabla, textvariable=variable, width=16)
            variable.trace_add("write", lambda *_: self.modificado())
            variables[clave], controles[clave] = variable, entrada
        registro = (variables, controles)
        controles["quitar"] = ttk.Button(
            self.tabla,
            text="Quitar",
            style="Compact.TButton",
            command=lambda: self.quitar(registro),
        )
        controles["aviso"] = ttk.Label(self.tabla, style="InputError.TLabel", wraplength=520)
        self.filas.append(registro)
        self.organizar()
        habilitar_desplazamiento(self.tabla, self.lienzo)
        if avisar:
            self.modificado()
            if self.columnas:
                controles[self.columnas[0][0]].focus_set()

    def organizar(self):
        for i, (_, controles) in enumerate(self.filas):
            for j, (clave, _, _, _) in enumerate(self.columnas):
                controles[clave].grid(row=1 + i * 2, column=j, sticky="ew", padx=(0, 8), pady=4)
            controles["quitar"].grid(row=1 + i * 2, column=len(self.columnas), padx=(4, 0))
            controles["aviso"].grid(
                row=2 + i * 2, column=0, columnspan=len(self.columnas), sticky="ew"
            )

    def quitar(self, registro):
        self.filas.remove(registro)
        for control in registro[1].values():
            control.destroy()
        self.organizar()
        self.modificado()

    def recoger(self):
        return [
            {clave: variable.get() for clave, variable in variables.items()}
            for variables, _ in self.filas
        ]

    def revisar(self, errores, mostrar_todos=False):
        primero = None
        general = errores.get("insumos") if mostrar_todos else None
        if general:
            self.aviso.configure(text=general)
            self.aviso.pack(fill="x", pady=8, before=self.tabla)
        else:
            self.aviso.pack_forget()
        for i, (variables, controles) in enumerate(self.filas):
            mensajes = []
            for clave, variable in variables.items():
                error = (
                    errores.get(f"insumos.{i}.{clave}") if mostrar_todos or variable.get() else None
                )
                controles[clave].state(["invalid"] if error else ["!invalid"])
                if error:
                    mensajes.append(error)
                    primero = primero or controles[clave]
            controles["aviso"].configure(text=" · ".join(mensajes))
        return primero


class GraficosCalidad(ttk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.firma = None

    def presentar(self, resultado, decimales):
        firma = (resultado, decimales)
        if self.firma == firma:
            return
        self.firma = firma
        for hijo in self.winfo_children():
            hijo.destroy()
        for grafico in resultado.graficos:
            zona = ttk.Frame(self, style="Panel.TFrame", padding=10)
            zona.pack(fill="x", pady=(12, 0))
            lienzo = LienzoGrafico(zona, grafico, decimales)
            lienzo.pack(fill="x")
            barra = ttk.Scrollbar(zona, orient="horizontal", command=lienzo.xview)
            barra.pack(fill="x")
            lienzo.configure(xscrollcommand=barra.set)
        for tabla in resultado.tablas:
            zona = ttk.Frame(self, style="Panel.TFrame", padding=12)
            zona.pack(fill="x", pady=(12, 0))
            ttk.Label(zona, text=tabla.titulo, style="CardTitle.TLabel").pack(
                anchor="w", pady=(0, 8)
            )
            contenedor = ttk.Frame(zona)
            contenedor.pack(fill="x")
            lista = ttk.Treeview(
                contenedor,
                columns=list(range(len(tabla.columnas))),
                show="headings",
                height=min(8, len(tabla.filas)),
            )
            for i, columna in enumerate(tabla.columnas):
                lista.heading(i, text=columna)
                lista.column(i, width=150, minwidth=110)
            for fila in tabla.filas:
                lista.insert("", "end", values=[celda_tabla(v, decimales) for v in fila])
            vertical = ttk.Scrollbar(contenedor, command=lista.yview)
            vertical.pack(side="right", fill="y")
            lista.pack(side="left", fill="x", expand=True)
            horizontal = ttk.Scrollbar(zona, orient="horizontal", command=lista.xview)
            horizontal.pack(fill="x")
            lista.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)


class LienzoGrafico(tk.Canvas):
    def __init__(self, padre, grafico, decimales):
        super().__init__(padre, width=1, highlightthickness=0)
        self.grafico, self.decimales = grafico, decimales
        self.es_grafico_tematizado = True
        vincular_colores(self, background="superficie")
        self.bind("<Configure>", lambda _: self.dibujar())
        self.dibujar()

    def dibujar(self):
        self.delete("all")
        colores = paleta(self)
        ancho, alto, trazos = componer_grafico(
            self.grafico, max(680, self.winfo_width()), self.decimales
        )
        self.configure(height=alto, scrollregion=(0, 0, ancho, alto))
        for t in trazos:
            p, color = t.puntos, colores[t.color]
            if t.tipo == "texto":
                self.create_text(
                    *p,
                    text=t.texto,
                    fill=color,
                    font=("Segoe UI", -t.tamano),
                    anchor={"start": "sw", "end": "se", "middle": "s"}[t.ancla],
                )
            elif t.tipo == "rectangulo":
                self.create_rectangle(*p, fill=color, outline="")
            elif t.tipo == "circulo":
                x, y, r = p
                self.create_oval(x - r, y - r, x + r, y + r, fill=color, outline="")
            elif t.tipo == "poligono":
                self.create_polygon(*p, fill=color, outline="")
            elif len(p) >= 4:
                self.create_line(*p, fill=color, width=2, dash=(6, 4) if t.discontinuo else ())
