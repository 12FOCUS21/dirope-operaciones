"use strict";

const $ = (id) => document.getElementById(id);
const form = $("calculadora");
const metodo = $("metodo");
const controles = new Map();
const clavesEntrada = new WeakMap();
const erroresVisibles = new Map();
const revisionWeb = new URL(document.currentScript.src).search;
const borradores = new Map();
const ultimoModo = new Map();
const modos = [];
const revisados = new Set();
let worker,
  espera,
  activo,
  listo = false,
  pendiente = null,
  secuencia = 0,
  informeURL,
  csvURL;
let revision,
  demorar,
  esperaCalculo,
  mostrarTodo = false,
  editado = false;

function nodo(etiqueta, clase, texto) {
  const elemento = document.createElement(etiqueta);
  if (clase) elemento.className = clase;
  if (texto !== undefined) elemento.textContent = texto;
  return elemento;
}

function estado(mensaje, fallo = false) {
  $("estado").textContent = mensaje;
  $("estado").parentElement.classList.toggle("fallo", fallo);
  $("refrescar").hidden = !listo;
  $("reintentar").hidden = !fallo;
}

function detenerMotor() {
  listo = false;
  clearTimeout(espera);
  worker?.terminate();
  worker = undefined;
  invalidar();
  $("calcular").disabled = true;
}

function fallo(
  mensaje = "No se pudo cargar el motor. Revisa la conexión, reintenta o descarga el ZIP de escritorio.",
) {
  detenerMotor();
  estado(mensaje, true);
}

function arrancar() {
  detenerMotor();
  estado("Cargando el motor de cálculo. Ya puedes elegir un ejercicio y editar sus datos.");
  if (location.protocol === "file:") {
    fallo("Abre DIROPE desde GitHub Pages o un servidor web; no desde un archivo HTML local.");
    return;
  }
  if (!window.WebAssembly || !window.Worker) {
    fallo(
      "Este navegador no admite el motor. Prueba con uno actualizado o usa el ZIP de escritorio.",
    );
    return;
  }
  try {
    const ruta = new URL("motor.js", location.href);
    ruta.search = revisionWeb;
    const motor = new Worker(ruta);
    worker = motor;
    espera = setTimeout(
      () =>
        fallo(
          "El motor tardó demasiado. Revisa la conexión y reintenta, o usa el ZIP de escritorio.",
        ),
      90000,
    );
    motor.onerror = () => {
      if (worker === motor)
        fallo("Se interrumpió el motor. Reintenta para continuar o usa el ZIP de escritorio.");
    };
    motor.onmessageerror = () => {
      if (worker === motor) fallo();
    };
    motor.onmessage = ({ data }) => {
      if (worker !== motor) return;
      if (data.tipo === "fallo") return fallo();
      if (data.tipo === "listo") {
        clearTimeout(espera);
        listo = true;
        $("calcular").disabled = false;
        estado("Motor listo. El cálculo se ejecuta en este dispositivo.");
        revisar();
      }
      // Cada edición invalida los identificadores de respuestas que aún están en camino.
      if (data.tipo === "respuesta" && data.id === pendiente) presentar(data.resultado);
      if (data.tipo === "revisado" && data.id === revision) mostrarErrores(data.errores, false);
    };
  } catch (error) {
    console.error(error);
    fallo();
  }
}

function retirarError(clave) {
  const { entrada, error } = erroresVisibles.get(clave);
  entrada.removeAttribute("aria-invalid");
  error.hidden = true;
  error.textContent = "";
  erroresVisibles.delete(clave);
}

function invalidar({ conservarErrores = false } = {}) {
  clearTimeout(demorar);
  clearTimeout(esperaCalculo);
  revision = null;
  pendiente = null;
  $("calcular").disabled = !listo;
  $("resultado").hidden = true;
  if (informeURL) {
    $("informe").removeAttribute("src");
    $("abrir-informe").removeAttribute("href");
    $("descargar-informe").removeAttribute("href");
    $("ver-graficos").removeAttribute("href");
    URL.revokeObjectURL(informeURL);
    informeURL = undefined;
  }
  if (csvURL) {
    $("descargar-csv").removeAttribute("href");
    URL.revokeObjectURL(csvURL);
    csvURL = undefined;
  }
  if (!conservarErrores) {
    for (const clave of erroresVisibles.keys()) retirarError(clave);
    $("insumos-error").hidden = true;
    $("insumos-error").textContent = "";
  }
  if (!erroresVisibles.size && $("insumos-error").hidden) {
    $("validacion").textContent = "";
    $("validacion").classList.remove("error");
  }
}

function campo(def, clave, valor) {
  const caja = nodo("div", "campo");
  const casilla = def.tipo === "casilla";
  const etiqueta = nodo("label", casilla ? "casilla" : "", def.etiqueta);
  const entrada = nodo(def.tipo === "opciones" ? "select" : "input");
  if (def.tipo === "opciones") {
    for (const opcion of def.opciones) entrada.add(new Option(opcion));
  } else {
    entrada.type = casilla ? "checkbox" : "text";
    if (def.tipo === "numero") {
      entrada.spellcheck = false;
      entrada.autocomplete = "off";
    }
  }
  if (casilla) {
    entrada.checked = Boolean(valor);
    etiqueta.prepend(entrada);
    caja.append(etiqueta);
  } else {
    entrada.value = valor ?? def.valor ?? def.opciones?.[0] ?? "";
    caja.append(etiqueta, entrada);
  }
  const ayuda = nodo("small", "", def.ayuda || "");
  const error = nodo("small", "error");
  error.hidden = true;
  if (def.ayuda) caja.append(ayuda);
  caja.append(error);
  registrarCampo({ entrada, etiqueta, error, ayuda, def }, clave);
  return caja;
}

function registrarCampo(control, clave) {
  const { entrada, etiqueta, ayuda, error, def } = control;
  clavesEntrada.set(entrada, clave);
  entrada.id = `entrada-${clave.replaceAll(".", "-")}`;
  etiqueta.htmlFor = entrada.id;
  ayuda.id = `${entrada.id}-ayuda`;
  error.id = `${entrada.id}-error`;
  entrada.setAttribute("aria-describedby", def.ayuda ? `${ayuda.id} ${error.id}` : error.id);
  controles.set(clave, control);
}

function contarFilas() {
  const total = $("filas").childElementCount;
  $("cantidad-filas").textContent = `${total} ${total === 1 ? "fila" : "filas"}`;
}

function valorDe(entrada) {
  return entrada.type === "checkbox" ? entrada.checked : entrada.value;
}

function leerFilas() {
  return Array.from($("filas").children, (_, indice) =>
    Object.fromEntries(
      modos[activo].tabla.campos.map(({ clave }) => [
        clave,
        valorDe(controles.get(`insumos.${indice}.${clave}`).entrada),
      ]),
    ),
  );
}

function crearFila(valores, indice) {
  const tabla = modos[activo].tabla;
  const fila = nodo("fieldset", "fila");
  fila.dataset.indice = indice;
  const grilla = nodo("div", "grilla");
  for (const def of tabla.campos)
    grilla.append(campo(def, `insumos.${indice}.${def.clave}`, valores[def.clave]));
  const quitar = nodo("button", "secundario quitar", "Quitar fila");
  quitar.type = "button";
  quitar.setAttribute("aria-label", `Quitar fila ${indice + 1}`);
  quitar.onclick = () => quitarFila(fila);
  fila.append(nodo("legend", "", `Fila ${indice + 1}`), grilla, quitar);
  return fila;
}

function quitarFila(fila) {
  const indice = Number(fila.dataset.indice);
  const anteriores = new Map(controles);
  const visitados = new Set(revisados);
  invalidar();
  fila.remove();
  for (const clave of controles.keys()) if (clave.startsWith("insumos.")) controles.delete(clave);
  revisarFilasDeNuevo();
  // Reindexa las etiquetas y la validación sin destruir los campos que siguen en uso.
  Array.from($("filas").children).forEach((actual, i) => {
    const anterior = actual.dataset.indice;
    actual.dataset.indice = i;
    actual.querySelector("legend").textContent = `Fila ${i + 1}`;
    actual.querySelector(".quitar").setAttribute("aria-label", `Quitar fila ${i + 1}`);
    for (const def of modos[activo].tabla.campos) {
      const previa = `insumos.${anterior}.${def.clave}`;
      const clave = `insumos.${i}.${def.clave}`;
      registrarCampo(anteriores.get(previa), clave);
      if (visitados.has(previa)) revisados.add(clave);
    }
  });
  editado = true;
  contarFilas();
  revisar();
  const siguiente = $("filas").children[indice] || $("filas").lastElementChild;
  (siguiente?.querySelector("input, select") || $("agregar")).focus();
}

function renderizarFilas(filas) {
  for (const clave of controles.keys()) if (clave.startsWith("insumos.")) controles.delete(clave);
  $("filas").replaceChildren(...(modos[activo].tabla ? filas.map(crearFila) : []));
  contarFilas();
}

function leerEjercicio() {
  const modo = modos[activo];
  const datos = { modo: modo.nombre };
  for (const [clave, { entrada }] of controles) {
    if (!clave.startsWith("insumos.")) datos[clave] = valorDe(entrada);
  }
  if (modo.tabla) datos.insumos = leerFilas();
  return { modulo: modo.modulo, datos, titulo: $("nombre").value, enunciado: $("enunciado").value };
}

// Cada método conserva sus entradas solo mientras la página siga abierta.
function guardarBorrador() {
  borradores.set(activo, {
    ...leerEjercicio(),
    ejemplo: $("ejemplo").value,
    abrir: $("planteamiento").open,
    cambiado: editado,
  });
}

function actualizarCalidad() {
  const porcentaje = controles.get("medida_calidad")?.entrada.value === "%";
  for (const { def, ayuda } of controles.values()) {
    if (def.ayuda_porcentaje) ayuda.textContent = porcentaje ? def.ayuda_porcentaje : def.ayuda;
  }
}

function mostrarModo(caso) {
  activo = metodo.selectedIndex;
  const modo = modos[activo];
  const borrador = borradores.get(activo) || {};
  ultimoModo.set(modo.modulo, activo);
  for (const boton of $("modulos").children)
    boton.setAttribute("aria-pressed", String(boton.dataset.modulo === modo.modulo));
  $("objetivo").textContent = modo.ayuda;
  $("orientacion").hidden = !modo.orientacion;
  $("orientacion-entrada").textContent = modo.orientacion?.[0] || "";
  $("orientacion-salida").textContent = modo.orientacion?.[1] || "";
  $("ejemplo").replaceChildren(...modo.ejemplos.map((e, i) => new Option(e.nombre, i)));
  if (!caso && borrador.ejemplo !== undefined) $("ejemplo").value = borrador.ejemplo;
  mostrarCampos(caso ? { ...caso, titulo: caso.nombre, abrir: true } : borrador);
}

function mostrarCasos(lista, casos) {
  $(lista).replaceChildren(
    ...casos.map((caso) => {
      const item = nodo("li");
      const boton = nodo("button", "secundario");
      const [prefijo, ...partes] = caso.nombre.split(" · ");
      const numero = caso.modulo === "calidad" ? caso.codigo : prefijo;
      const referencia = partes.at(-1)?.startsWith("Problema ") ? partes.pop() : "";
      boton.setAttribute("aria-label", caso.nombre);
      boton.append(nodo("span", "numero-caso", numero), nodo("span", "separador", " · "));
      const detalle = nodo("span", "detalle-caso", partes.join(" · "));
      if (referencia) {
        detalle.append(
          nodo("span", "separador", " · "),
          nodo("span", "referencia-caso", referencia),
        );
      }
      boton.append(detalle);
      boton.type = "button";
      boton.onclick = () => {
        const destino = modos.findIndex(
          (m) => m.modulo === caso.modulo && m.nombre === caso.datos.modo,
        );
        guardarBorrador();
        if (
          borradores.get(destino)?.cambiado &&
          !confirm("¿Reemplazar los datos de este método por los de este ejercicio?")
        )
          return;
        metodo.value = destino;
        mostrarModo(caso);
        $("nombre").focus();
      };
      item.append(boton);
      return item;
    }),
  );
}

function mostrarCampos({
  datos = {},
  titulo = "",
  enunciado = "",
  abrir = false,
  cambiado = false,
} = {}) {
  const modo = modos[activo];
  invalidar();
  editado = cambiado;
  revisados.clear();
  mostrarTodo = false;
  controles.clear();
  $("nombre").value = titulo;
  $("enunciado").value = enunciado;
  $("planteamiento").open = abrir;
  $("nota").hidden = !modo.nota;
  $("nota-texto").textContent = modo.nota;
  $("campos").replaceChildren(
    ...modo.grupos.map((grupo) => {
      const seccion = nodo("fieldset", "grupo");
      const grilla = nodo("div", "grilla");
      for (const def of grupo.campos) grilla.append(campo(def, def.clave, datos[def.clave]));
      seccion.append(nodo("legend", "", grupo.titulo), grilla);
      return seccion;
    }),
  );
  $("insumos").hidden = !modo.tabla;
  if (modo.tabla) {
    $("insumos-titulo").textContent = modo.tabla.titulo;
    $("insumos-ayuda").textContent = modo.tabla.ayuda;
  }
  renderizarFilas(datos.insumos ?? modo.tabla?.filas ?? []);
  actualizarCalidad();
}

function revisarFilasDeNuevo() {
  for (const clave of revisados) if (clave.startsWith("insumos.")) revisados.delete(clave);
}

function revisar() {
  if (!listo || informeURL || pendiente !== null || (revisados.size === 0 && !mostrarTodo)) return;
  clearTimeout(demorar);
  revision = ++secuencia;
  demorar = setTimeout(
    () => worker?.postMessage({ tipo: "revisar", id: revision, solicitud: leerEjercicio() }),
    160,
  );
}

function mostrarErrores(errores, enfocar, mensaje) {
  // Mantener en su sitio los avisos que siguen vigentes evita saltos al escribir.
  const habiaAvisos = erroresVisibles.size > 0 || !$("insumos-error").hidden;
  for (const clave of erroresVisibles.keys()) {
    if (!errores[clave]) retirarError(clave);
  }
  let primero;
  for (const [clave, mensajeCampo] of Object.entries(errores)) {
    const control = controles.get(clave);
    if (!control || !(mostrarTodo || revisados.has(clave))) continue;
    if (control.error.textContent !== mensajeCampo) {
      control.entrada.setAttribute("aria-invalid", "true");
      control.error.textContent = mensajeCampo;
      control.error.hidden = false;
      erroresVisibles.set(clave, control);
    }
    primero ??= control.entrada;
  }
  if (mostrarTodo && errores.insumos) {
    $("insumos-error").hidden = false;
    if ($("insumos-error").textContent !== errores.insumos)
      $("insumos-error").textContent = errores.insumos;
    primero ??= $("agregar");
  } else {
    $("insumos-error").hidden = true;
    $("insumos-error").textContent = "";
  }
  if (mostrarTodo && (primero || enfocar || habiaAvisos)) {
    const resumen =
      mensaje || errores.modo || (primero ? "Revisa los avisos junto a los datos." : "");
    $("validacion").classList.toggle("error", Boolean(resumen));
    if ($("validacion").textContent !== resumen) $("validacion").textContent = resumen;
  }
  if (enfocar) (primero || $("calcular")).focus();
}

function presentar(resultado) {
  clearTimeout(esperaCalculo);
  pendiente = null;
  $("calcular").disabled = false;
  if (resultado.errores || resultado.mensaje) {
    mostrarTodo = true;
    mostrarErrores(resultado.errores || {}, true, resultado.mensaje);
    return;
  }
  $("validacion").textContent = "Cálculo completado.";
  $("principal").hidden = !resultado.principal;
  $("respuesta-titulo").textContent = resultado.principal?.titulo || "";
  $("respuesta-valor").textContent = resultado.principal?.valor || "";
  $("interpretacion").textContent = resultado.interpretacion;
  informeURL = URL.createObjectURL(new Blob([resultado.html], { type: "text/html;charset=utf-8" }));
  $("informe").src = `${informeURL}#procedimiento`;
  $("abrir-informe").href = informeURL;
  $("descargar-informe").href = informeURL;
  $("ver-graficos").href = `${informeURL}#resultados`;
  csvURL = URL.createObjectURL(
    new Blob(["\ufeff", resultado.csv], { type: "text/csv;charset=utf-8" }),
  );
  $("descargar-csv").href = csvURL;
  $("resultado").hidden = false;
  $("h-resultado").focus();
}

$("reintentar").addEventListener("click", arrancar);
$("refrescar").addEventListener("click", arrancar);
metodo.addEventListener("change", () => {
  guardarBorrador();
  mostrarModo();
});
$("cargar").addEventListener("click", () => {
  const ejemplo = modos[activo].ejemplos[$("ejemplo").selectedIndex];
  if (editado && !confirm("¿Cargar el ejemplo y reemplazar los datos de este método?")) return;
  mostrarCampos({ ...ejemplo, titulo: ejemplo.nombre, abrir: true });
});
$("agregar").addEventListener("click", () => {
  const indice = $("filas").childElementCount;
  $("filas").append(crearFila({}, indice));
  contarFilas();
  invalidar({ conservarErrores: true });
  editado = true;
  revisar();
  const columna =
    modos[activo].tabla.campos.find((c) => c.clave === "nombre") || modos[activo].tabla.campos[0];
  controles.get(`insumos.${indice}.${columna.clave}`).entrada.focus();
});
form.addEventListener("input", ({ target }) => {
  if (target === metodo || target === $("ejemplo")) return;
  invalidar({ conservarErrores: true });
  editado = true;
  if (target.id === "entrada-medida_calidad") actualizarCalidad();
  revisar();
});
form.addEventListener("focusout", ({ target }) => {
  const clave = clavesEntrada.get(target);
  if (clave && controles.get(clave)?.entrada === target) {
    revisados.add(clave);
    revisar();
  }
});
form.addEventListener("submit", (evento) => {
  evento.preventDefault();
  if (!listo || pendiente !== null) return;
  invalidar();
  $("validacion").textContent = "Calculando…";
  $("calcular").disabled = true;
  pendiente = ++secuencia;
  esperaCalculo = setTimeout(
    () =>
      fallo(
        "El cálculo tardó demasiado. Se conservan tus datos: pulsa Reintentar para recuperar el motor.",
      ),
    30000,
  );
  worker.postMessage({ tipo: "calcular", id: pendiente, solicitud: leerEjercicio() });
});

// preparar_web.py inserta el catálogo en el HTML para poder editar mientras arranca Python.
function cargarCatalogo() {
  const datos = JSON.parse($("catalogo-web").textContent);
  const orden = document.createDocumentFragment();
  for (const modulo of datos.modulos) {
    const primero = modos.length;
    const acceso = nodo("button", "acceso-modulo");
    acceso.type = "button";
    acceso.dataset.modulo = modulo.clave;
    acceso.append(
      nodo("span", "acceso-nombre", modulo.nombre),
      nodo("span", "acceso-detalle", `${modulo.modos.length} métodos`),
    );
    acceso.onclick = () => {
      guardarBorrador();
      metodo.selectedIndex = ultimoModo.get(modulo.clave) ?? primero;
      mostrarModo();
      metodo.focus();
    };
    $("modulos").append(acceso);
    const grupo = nodo("optgroup");
    grupo.label = modulo.nombre;
    for (const modo of modulo.modos) {
      grupo.append(new Option(modo.nombre, modos.length));
      modos.push({ ...modo, modulo: modulo.clave });
    }
    orden.append(grupo);
  }
  metodo.replaceChildren(orden);
  $("formato").textContent = datos.formato;
  mostrarModo();
  mostrarCasos("casos-practica", datos.practica);
  mostrarCasos("casos-complementarios", datos.complementarios);
  mostrarCasos("casos-calidad", datos.calidad);
  $("complementarios").hidden = !datos.complementarios.length;
  $("controles").disabled = false;
}

try {
  cargarCatalogo();
  arrancar();
} catch (error) {
  console.error(error);
  estado("No se pudo abrir el formulario. Recarga la página o usa el ZIP de escritorio.");
}
