# Viabilidad y requisitos pendientes

DIROPE Calc usa un motor común de Python y dos interfaces: Tkinter en escritorio y un Web Worker con Pyodide en el navegador. El motor y los informes son independientes de Tkinter. Consulta la [decisión de arquitectura](diseno/ARQUITECTURA.md) para comparar alternativas de frontend y backend.

## Rediseño implementado

- Inicio con cuatro tarjetas, historial real y navegación lateral dentro de los módulos.
- Comparación multifactor de hasta tres escenarios en total y costos directos.
- Calidad como producción conforme o valor de producción por categorías.
- Gestión de calidad: Pareto, Ishikawa, X̄–R, gráfica p y Cp/Cpk, con 13 ejemplos, tablas y gráficos compartidos por escritorio e informes web/PDF. Alcance y supuestos en [INTEGRACION_CALIDAD.md](INTEGRACION_CALIDAD.md).
- Meta de capacidad directa o por crecimiento, plantilla opcional y techo estricto en el flujo actual.
- Procedimiento guiado y acceso directo a resultados con el mismo cálculo.
- Borradores durante la sesión y guardado local en JSON versionado.
- Informes copiables y exportación local a HTML, PDF A4 y CSV de resultados. La exportación PDF usa ReportLab como dependencia opcional.

Las funciones heredadas de capacidad conservan el ajuste de personal documentado para sus llamadores. La interfaz utiliza el cálculo explícito con techo y personal incremental donde corresponde.

## Pendientes de la versión 1.0

| Requisito | Estado |
|---|---|
| Exportación nativa a Word y Excel | Pendiente |
| Ejecutable sin instalación de Python | Pendiente |
| Verificación en macOS, lectores de pantalla y escalado de Windows | Pendiente |
| Medición formal de cobertura y del objetivo de rendimiento | Pendiente |

Las comparaciones usan una unidad y moneda comunes declaradas por el usuario. Las conversiones son manuales. La aplicación implementa modelos específicos de productividad, capacidad y calidad y toma las cifras de los campos del formulario.
