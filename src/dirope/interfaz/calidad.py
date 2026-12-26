"""Edición de observaciones de calidad, independiente de la presentación de resultados."""

import tkinter as tk
from tkinter import ttk

from ..calidad_datos import COLUMNAS
from .componentes import habilitar_desplazamiento


class EditorCalidad(ttk.Frame):
    def __init__(self, padre, modificado, lienzo, *, revisar, enfocar):
        super().__init__(padre, style="Panel.TFrame", padding=16)
        self.modificado, self.lienzo = modificado, lienzo
        self.revisar_entradas, self.enfocar = revisar, enfocar
        self.revisadas = set()
        self.mostrar_todos = False
        self.modo = None
        self.filas = []
        self.columnas = ()
        self.aviso = ttk.Label(self, style="InputError.TLabel", wraplength=550, width=1)
        self.cabecera = ttk.Frame(self, style="Card.TFrame")
        self.cabecera.pack(fill="x")
        ttk.Label(self.cabecera, text="Observaciones", style="CardTitle.TLabel").pack(side="left")
        self.contador = ttk.Label(self.cabecera, style="InputHint.TLabel")
        self.contador.pack(side="left", padx=12)
        self.boton_agregar = ttk.Button(self.cabecera, text="+ Añadir fila", command=self.agregar)
        self.boton_agregar.pack(side="right")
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
        self.revisadas.clear()
        self.mostrar_todos = False
        self.aviso.pack_forget()
        if not self.columnas:
            self.pack_forget()
            return
        self.pack(fill="x", pady=(12, 0))
        ttk.Label(self.tabla, text="Fila", style="CardSection.TLabel").grid(
            row=0, column=0, sticky="nw", padx=(0, 10)
        )
        for i, (_, etiqueta, _, ayuda) in enumerate(self.columnas, 1):
            marco = ttk.Frame(self.tabla, style="Card.TFrame")
            marco.grid(row=0, column=i, sticky="ew", padx=(0, 8))
            ttk.Label(marco, text=etiqueta, style="CardSection.TLabel").pack(anchor="w")
            guia = ttk.Label(marco, text=ayuda, style="InputHint.TLabel", wraplength=230, width=1)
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
            entrada.bind("<FocusOut>", self.revisar_al_salir)
            variable.trace_add("write", lambda *_: self.modificado())
            variables[clave], controles[clave] = variable, entrada
        registro = (variables, controles)
        controles["numero"] = ttk.Label(self.tabla, style="InputHint.TLabel")
        controles["quitar"] = ttk.Button(
            self.tabla,
            text="Quitar",
            style="Compact.TButton",
            command=lambda: self.quitar(registro),
        )
        controles["aviso"] = ttk.Label(
            self.tabla, style="InputError.TLabel", wraplength=520, width=1
        )
        self.filas.append(registro)
        # Coloca y vincula solo la fila nueva: cargar n filas requiere trabajo lineal.
        self.organizar(len(self.filas) - 1)
        for control in controles.values():
            habilitar_desplazamiento(control, self.lienzo)
        if avisar:
            self.modificado()
            if self.columnas:
                self.enfocar(controles[self.columnas[0][0]])

    def organizar(self, desde=0):
        self.contador.configure(text=f"{len(self.filas)} observaciones")
        for i in range(desde, len(self.filas)):
            controles = self.filas[i][1]
            controles["numero"].configure(text=str(i + 1))
            controles["numero"].grid(row=1 + i * 2, column=0, padx=(0, 10))
            for j, (clave, _, _, _) in enumerate(self.columnas, 1):
                controles[clave].grid(row=1 + i * 2, column=j, sticky="ew", padx=(0, 8), pady=4)
            controles["quitar"].grid(row=1 + i * 2, column=len(self.columnas) + 1, padx=(4, 0))
            controles["aviso"].grid(
                row=2 + i * 2, column=1, columnspan=len(self.columnas), sticky="ew"
            )

    def quitar(self, registro):
        indice = self.filas.index(registro)
        self.filas.remove(registro)
        for control in registro[1].values():
            self.revisadas.discard(control)
            control.destroy()
        self.organizar(indice)
        self.modificado()
        self.enfocar(self.primera_entrada(min(indice, len(self.filas) - 1)))

    def primera_entrada(self, indice=0):
        if self.filas and self.columnas:
            return self.filas[indice][1][self.columnas[0][0]]
        return self.boton_agregar

    def revisar_al_salir(self, evento):
        if evento.widget.winfo_viewable():
            self.revisadas.add(evento.widget)
            self.revisar_entradas()

    def recoger(self):
        return [
            {clave: variable.get() for clave, variable in variables.items()}
            for variables, _ in self.filas
        ]

    def revisar(self, errores, mostrar_todos=False):
        primero = None
        self.mostrar_todos |= mostrar_todos
        general = errores.get("insumos") if self.mostrar_todos else None
        if general:
            self.aviso.configure(text=general)
            self.aviso.pack(fill="x", pady=8, before=self.tabla)
        else:
            self.aviso.pack_forget()
        for i, (variables, controles) in enumerate(self.filas):
            mensajes = []
            for clave, variable in variables.items():
                if mostrar_todos:
                    self.revisadas.add(controles[clave])
                error = (
                    errores.get(f"insumos.{i}.{clave}")
                    if controles[clave] in self.revisadas or variable.get()
                    else None
                )
                controles[clave].state(["invalid"] if error else ["!invalid"])
                if error:
                    mensajes.append(error)
                    primero = primero or controles[clave]
            controles["aviso"].configure(text=" · ".join(mensajes))
        return primero or (self.boton_agregar if general else None)
