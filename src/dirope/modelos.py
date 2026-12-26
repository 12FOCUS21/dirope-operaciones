"""Modelos independientes de la interfaz gráfica."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Insumo:
    nombre: str
    cantidad: float
    precio: float
    es_laboral: bool = False


@dataclass(frozen=True)
class Paso:
    """Reúne la fórmula, los valores sustituidos y el resultado de una operación."""

    titulo: str
    explicacion: str
    formula: str
    sustitucion: str
    resultado: float
    unidad: str
    auxiliar: bool = False


@dataclass(frozen=True)
class SerieGrafico:
    """Serie numérica ya calculada; los dibujantes solo cambian su presentación."""

    nombre: str
    valores: tuple[float, ...]
    estilo: str = "linea"
    eje: str = "izquierdo"


@dataclass(frozen=True)
class Grafico:
    """Descripción común para Canvas, SVG y PDF, sin dependencias gráficas."""

    tipo: str
    titulo: str
    etiquetas: tuple[str, ...] = ()
    series: tuple[SerieGrafico, ...] = ()
    eje_x: str = "Muestra"
    eje_y: str = ""
    alertas: tuple[int, ...] = ()
    grupos: tuple[tuple[str, tuple[str, ...]], ...] = ()
    efecto: str = ""
    abscisas: tuple[float, ...] = ()
    referencias: tuple[tuple[str, float], ...] = ()


@dataclass(frozen=True)
class TablaResultado:
    titulo: str
    columnas: tuple[str, ...]
    filas: tuple[tuple, ...]


@dataclass(frozen=True)
class Resultado:
    """Agrupa los pasos e indicadores que comparten las pantallas y los informes."""

    pasos: tuple[Paso, ...]
    interpretacion: str
    indicadores: tuple[Paso, ...] = ()
    serie: tuple[tuple[str, float], ...] = ()
    unidad_grafico: str = ""
    titulo_grafico: str = ""
    tipo_grafico: str = "barras"
    principal: Paso | None = None
    graficos: tuple[Grafico, ...] = ()
    tablas: tuple[TablaResultado, ...] = ()

    @property
    def procedimiento(self):
        return tuple(paso for paso in self.pasos if not paso.auxiliar)

    @property
    def detalles(self):
        return tuple(paso for paso in self.pasos if paso.auxiliar)
