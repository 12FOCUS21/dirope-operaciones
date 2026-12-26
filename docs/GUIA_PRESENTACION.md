# Recorrido para la presentación

## Abrir la copia local

Desde la carpeta del proyecto, ejecuta **`python iniciar.py`** o abre **`Abrir_programa.bat`**. Esta copia funciona sin internet. El PDF directo utiliza ReportLab; el HTML y los gráficos funcionan también en modo básico.

## Demostración de 5–7 minutos

Empieza mostrando las cuatro áreas de Inicio y los temas **Claro**, **Oscuro** y **Aurora**. En una herramienta de calidad, «Qué necesitas / Qué obtienes» explica las entradas y el alcance del análisis antes de rellenar datos.

1. **Productividad:** Inicio → Chuck Sox. Revisa Datos y avanza por Identificación y Desarrollo. Resultados: **3** y **3.125 cajas/h-persona**, cambio **4.166667 %**. Explica que fórmula, sustitución y unidad acompañan al resultado.
2. **Pareto:** Inicio → Ejemplos de gestión de calidad → Notas bajas. Pulsa Ver resultado. Hay **68 casos**; las primeras **4 causas** acumulan **82.352941 %**. Muestra las barras, la curva acumulada y el umbral del 80 %.
3. **Control:** abre Envases. La **muestra 5** está fuera de límites. Revisa la tabla y explica que se cuentan artículos no conformes, no múltiples defectos por pieza.
4. **Capacidad:** abre Llenado de frascos. Se obtiene **Cp ≈ 1.470588** y **Cpk ≈ 1.058824**. Muestra la curva, la media y las especificaciones. La menor capacidad lateral refleja el descentrado; su interpretación requiere estabilidad y la conformidad estimada supone normalidad.
5. **Guardar y exportar:** en Resultados, exporta HTML o PDF y CSV. Vuelve a Inicio → Mi biblioteca y reabre el cálculo. Editarlo actualiza el mismo registro; Guardar copia crea otro.

Si tienes más tiempo, **Inscripción** muestra Ishikawa y **Pistones · media observada** muestra las dos cartas X̄–R con sus límites y unidades.

En Ishikawa, señala las bandas de categoría, las causas conectadas y el bloque del efecto. En las cartas de control, la leyenda define LCI, LC y LCS. En la web, cambia entre las tarjetas de área para mostrar que se recupera el método y el borrador de la sesión.

## Ideas para explicar el desarrollo

- Un único motor Python alimenta escritorio y navegador.
- Los gráficos representan el mismo resultado que se guarda y exporta.
- Se validan números finitos, dominios, conteos enteros y divisores; el redondeo visible no cambia las decisiones del cálculo.
- Los trece ejemplos nuevos amplían la práctica; los siete ejercicios oficiales conservan sus referencias.
- El escritorio guarda localmente. La edición web permite descargar informes y conserva borradores durante la sesión.

## Comprobar el equipo de presentación

```text
python iniciar.py --diagnostico
python iniciar.py --comprobar-interfaz
```

El segundo comando abre el recorrido de prueba con una biblioteca temporal y termina automáticamente. Para la exposición, abre después la aplicación normalmente. Los resultados de la revisión de esta entrega están en `VERIFICACION.md`.
