# Diseño de interfaz

Inicio presenta una cabecera de análisis, cuatro tarjetas con la finalidad y el número de métodos de cada área, y accesos a la biblioteca y al banco de práctica. A continuación aparecen **Práctica del curso** (1–7 en el orden de `DIROPE.01.docx`), **Ejercicios complementarios** (8A, 8B y 9), ejemplos de calidad y ejercicios recientes. Los ejemplos se distribuyen según el ancho disponible. Cada botón abre una copia editable.

La [referencia anterior de Inicio](referencias/inicio.png) se conserva como antecedente. El diseño actual utiliza superficies claras neutras, títulos azul tinta y acentos azul y verde azulado. Oscuro mantiene su contraste por capas; Aurora conserva su fondo ambiental.

- **Planteamiento.** Título y enunciado opcionales, selector de cálculo y ejemplos editables. Las herramientas de calidad describen «Qué necesitas» y «Qué obtienes».
- **Datos.** Campos según el modo. La vista previa comparte el resultado con el flujo guiado y señala qué entrada necesita revisión. La tabla multifactor permite cambiar de escenario, duplicar el inicial y desplazarse horizontalmente cuando las columnas exceden el ancho.
- **Identificación y desarrollo.** Datos utilizados y supuestos, seguidos por el procedimiento principal. Cada paso abre desde arriba y coloca fórmula, sustitución y resultado antes de sus explicaciones. El detalle desplegable lleva directamente a los costos individuales y otros cálculos auxiliares.
- **Resultados.** Respuesta principal, indicadores pertinentes, gráficos, tablas e interpretación. Desde esta etapa se accede al procedimiento, copia, PDF, HTML, CSV y guardado.

## Gráficos y tablas de calidad

Ishikawa muestra categorías en bandas, causas conectadas a la espina y el efecto en un bloque diferenciado. El alto se adapta a los textos, incluido el efecto; más de seis categorías se distribuyen en paneles consecutivos. El diagrama conserva todas las hipótesis y su tabla de consulta.

Las observaciones tienen numeración, contador y ayudas de columna. Añadir o eliminar una fila mantiene las entradas restantes y coloca el foco en una posición útil. Los avisos de campos vacíos permanecen visibles después de intentar calcular. Los gráficos de tema oscuro usan la paleta de trazos de alto contraste, independiente del azul de los botones.

En la web, cuatro tarjetas de área preceden al selector de método. Cada área recupera el método y borrador usados durante la sesión. Las guías son las mismas que en escritorio y se apilan en pantallas estrechas. Las acciones y los datos conservan controles nativos de teclado.

La cabecera web ofrece Claro, Oscuro y Aurora. `web/tema.js` aplica la preferencia antes de presentar la página; `web/estilos.css` usa variables semánticas para superficies, campos, avisos y resultados. La selección no vuelve a crear el formulario ni el informe. Solo se persiste el tema; si el almacenamiento está bloqueado o contiene un valor desconocido, la calculadora sigue disponible. Los informes conservan su presentación de impresión.

Las entradas válidas habilitan **Ver resultado**. Editar los datos invalida el resultado anterior. Cambiar de módulo conserva los borradores. El guardado automático en Desarrollo y Resultados conserva las entradas y una instantánea del procedimiento en JSON. Abrir recalcula; consultar la resolución guardada muestra la instantánea. La biblioteca permite buscar, filtrar y guardar variantes como copias.

## Cambio de cálculo y práctica

La jerarquía visual sigue la [tipografía de Windows](https://learn.microsoft.com/windows/apps/design/signature-experiences/typography), sus [guías de iconografía](https://learn.microsoft.com/en-us/windows/apps/design/iconography) y los [encabezados de GOV.UK](https://design-system.service.gov.uk/styles/headings): títulos prominentes, subtítulos de sección y texto de lectura diferenciados por tamaño, peso y espacio. Inicio y la barra lateral usan iconos de línea junto con etiquetas. Los botones, paneles e indicadores usan esquinas redondeadas sin reemplazar los controles de teclado.

El banco presenta primero un caso en prosa. La etapa **Datos** reúne los campos editables por unidades y criterios, escenarios, objetivo y personal; los insumos y las categorías conservan su propia tabla. Identificación y Desarrollo componen fórmulas y sustituciones con fracciones apiladas y signos de techo, sin instalar LaTeX. El texto original sigue disponible con Ctrl+C sobre la fórmula y en los informes.

Cada opción de **¿Qué calcular?** conserva durante la sesión su propio título, enunciado, datos e identificador. Una opción sin borrador se abre limpia; volver restaura sus entradas, pero no reutiliza resultados de otro cálculo. Los ejemplos se filtran por método. **Nuevo problema** limpia únicamente la opción activa y el cierre avisa también de borradores ocultos sin guardar.

**Inicio → Banco de práctica** permite filtrar y abrir 1 000 casos sintéticos, 100 por cada uno de los 10 métodos. Abrir no llena la biblioteca personal: el guardado ocurre al desarrollar. El banco reproducible incluye respuestas independientes calculadas con fracciones racionales y variaciones de unidades, costos, calidad, escenarios, producción y personal.

La verificación intensiva utiliza una biblioteca temporal: 1 000 ejercicios y 112 secuencias de cambio entre opciones, en ambos temas, incluyendo recuperación de opciones con borradores propios. Las pruebas del banco comprueban además el rechazo de 24 584 entradas inválidas. Esta cobertura no equivale a descartar todos los errores posibles.

## Tema claro y oscuro

El selector **Tema** permanece visible en la cabecera. Las dos paletas distinguen los fondos, campos y cabeceras por capas de azul, con verde para resultados y ámbar para notas. La negrita identifica acciones, títulos y cifras; la cursiva señala interpretación y supuestos. Se actualizan estilos ttk, menús, texto, listas desplegables, tablas y gráficos sin reconstruir formularios ni alterar resultados. Los controles nuevos reciben el tema vigente, incluidas las ventanas de biblioteca e informe. La preferencia se guarda aparte del historial; un error de escritura conserva el tema durante la sesión y avisa al usuario.

La revisión incluyó una captura real de Resultados en oscuro, pruebas de contraste mínimo 4.5:1 para texto principal, secundario, acento y errores, cambio repetido de tema con biblioteca e informe abiertos y comprobación de persistencia al reiniciar. Los marcos y diálogos nativos del sistema no se fuerzan a otro aspecto. La opción «Capacidad y personal» se divide en dos líneas para evitar el corte observado en la barra lateral.

Tab y Shift+Tab recorren los controles. Enter activa la acción correspondiente y Alt+Inicio regresa al inicio. La animación es opcional y empieza desactivada.

La comprobación de Tkinter cubre ventanas de 960 × 600 y 1280 × 760 en Windows y simula un aumento del 25 % en la escala de Tk. macOS, lectores de pantalla y otros ajustes de pantalla requieren validación adicional.
