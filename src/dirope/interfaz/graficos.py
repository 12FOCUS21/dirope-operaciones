"""Presenta los gráficos vectoriales y tablas del motor, sin recalcular resultados."""

import tkinter as tk
from tkinter import ttk

from ..graficos import componer_grafico
from ..informe import celda_tabla
from .temas import paleta, vincular_colores


class GraficosResultado(ttk.Frame):
    def __init__(self, padre):
        super().__init__(padre)
        self.firma = None

    def presentar(self, resultado, decimales):
        firma = (resultado.graficos, resultado.tablas, decimales)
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
                height=max(1, min(8, len(tabla.filas))),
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
        self.firma = None
        self.tarea = None
        self.es_grafico_tematizado = True
        vincular_colores(self, background="superficie")
        self.bind("<Configure>", self.programar)
        self.bind("<Destroy>", self.cancelar, add="+")
        self.dibujar()

    def cancelar(self, evento=None):
        if evento is not None and evento.widget is not self:
            return
        if self.tarea is not None:
            self.after_cancel(self.tarea)
            self.tarea = None

    def programar(self, evento=None):
        if self.tarea is None:
            self.tarea = self.after_idle(self.dibujar)

    def dibujar(self):
        self.cancelar()
        colores = dict(paleta(self))
        # El azul de los botones no tiene contraste suficiente como trazo sobre el tema oscuro.
        colores["primario"] = colores["graficos"][0]
        ancho = max(680, self.winfo_width())
        firma = (ancho, self.decimales, tuple(colores.items()))
        if self.firma == firma:
            return
        ancho, alto, trazos = componer_grafico(self.grafico, ancho, self.decimales)
        self.firma = firma
        self.delete("all")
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
