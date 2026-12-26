/* Prueba la app y el WebAssembly en navegadores reales, bajo una subruta como GitHub Pages. */
const assert = require("node:assert/strict");
const { readFile } = require("node:fs/promises");
const { createServer } = require("node:http");
const { resolve, extname, relative, isAbsolute } = require("node:path");
const motores = require("../../web/node_modules/playwright");

const raiz = resolve(__dirname, "../../build/web");
const prefijo = "/dirope-operaciones/";
const tipos = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript",
  ".css": "text/css",
  ".wasm": "application/wasm",
};
let bloquear = false;
let esperaMotor;
const servidor = createServer(async (req, res) => {
  try {
    const ruta = new URL(req.url, "http://127.0.0.1").pathname;
    if (esperaMotor && ruta.endsWith("/pyodide.js")) await esperaMotor;
    if (!ruta.startsWith(prefijo) || (bloquear && ruta.endsWith("/pyodide.js"))) throw new Error();
    const archivo = resolve(raiz, ruta.slice(prefijo.length) || "index.html");
    const interior = relative(raiz, archivo);
    if (interior.startsWith("..") || isAbsolute(interior)) throw new Error();
    const bytes = await readFile(archivo);
    res.writeHead(200, {
      "Content-Type": tipos[extname(archivo)] || "application/octet-stream",
      "Cache-Control": "no-store",
    });
    res.end(bytes);
  } catch {
    res.writeHead(404).end();
  }
});

async function listo(page) {
  await page.waitForFunction(
    () => document.querySelector("#estado").textContent.startsWith("Motor listo"),
    null,
    { timeout: 60000 },
  );
}

async function comprobarTemas(page) {
  const datos = await page
    .locator("#calculadora input")
    .evaluateAll((entradas) => entradas.map((entrada) => [entrada.id, entrada.value]));
  const informe = await page.locator("#informe").getAttribute("src");
  for (const tema of ["claro", "oscuro", "aurora"]) {
    await page.locator("#tema").selectOption(tema);
    assert.equal(await page.locator("html").getAttribute("data-tema"), tema);
    assert.deepEqual(
      await page
        .locator("#calculadora input")
        .evaluateAll((entradas) => entradas.map((entrada) => [entrada.id, entrada.value])),
      datos,
    );
    assert.equal(await page.locator("#informe").getAttribute("src"), informe);
    for (const ancho of [360, 1280]) {
      await page.setViewportSize({ width: ancho, height: 780 });
      assert.equal(
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
        true,
        `${tema}, ${ancho} px`,
      );
    }
    const contrastes = await page.evaluate(() => {
      function luminancia(color) {
        const canales = color
          .match(/[\d.]+/g)
          .slice(0, 3)
          .map(Number)
          .map((v) => {
            v /= 255;
            return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
          });
        return canales.reduce((total, v, i) => total + v * [0.2126, 0.7152, 0.0722][i], 0);
      }
      return [
        ["body", ":root"],
        [".tarjeta .muted", ".tarjeta"],
        [".orientacion h3", ".orientacion"],
        ["#tema", "#tema"],
        ["#calcular", "#calcular"],
        [".numero-caso", ".numero-caso"],
        ["#respuesta-valor", "#principal"],
        [".pie a", ":root"],
      ].map(([texto, fondo]) => {
        const a = luminancia(getComputedStyle(document.querySelector(texto)).color);
        const b = luminancia(getComputedStyle(document.querySelector(fondo)).backgroundColor);
        return [texto, (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)];
      });
    });
    for (const [selector, ratio] of contrastes)
      assert.ok(ratio >= 4.5, `${tema}: ${selector}, contraste ${ratio}`);
  }
  await page.setViewportSize({ width: 360, height: 780 });
}

async function probar(tipo, local) {
  const executablePath = tipo === "chromium" ? process.env.CHROME_BIN : undefined;
  const browser = await motores[tipo].launch({ executablePath });
  try {
    if (!process.env.DIROPE_URL) {
      let soltar;
      esperaMotor = new Promise((resolve) => {
        soltar = resolve;
      });
      const lento = await browser.newPage();
      try {
        await lento.goto(local);
        assert.match(await lento.locator("#estado").textContent(), /Cargando el motor/);
        assert.equal(await lento.locator("#calcular").isDisabled(), true);
        await lento.locator("#casos-practica button").first().click();
        const nombre = lento.locator("#nombre");
        await nombre.fill("Editable antes de cargar el motor");
        await nombre.focus();
        soltar();
        await listo(lento);
        assert.equal(await nombre.inputValue(), "Editable antes de cargar el motor");
        assert.equal(await nombre.evaluate((el) => el === document.activeElement), true);
        await lento.locator("#calcular").click();
        await lento.locator("#resultado").waitFor({ state: "visible" });
      } finally {
        soltar();
        esperaMotor = null;
        await lento.close();
      }
      bloquear = true;
      const fallo = await browser.newPage();
      await fallo.goto(local);
      await fallo.locator("#reintentar").waitFor({ state: "visible" });
      assert.match(await fallo.locator("#estado").textContent(), /No se pudo cargar/);
      assert.equal(await fallo.locator("#calcular").isDisabled(), true);
      await fallo.locator("#casos-practica button").first().click();
      await fallo.locator("#nombre").fill("Edición durante un fallo de carga");
      bloquear = false;
      await fallo.locator("#reintentar").click();
      await listo(fallo);
      assert.equal(
        await fallo.locator("#nombre").inputValue(),
        "Edición durante un fallo de carga",
      );
      await fallo.close();
    }
    const context = await browser.newContext({ viewport: { width: 360, height: 780 } });
    const page = await context.newPage();
    await page.clock.install();
    await page.addInitScript(() => {
      const enviar = Worker.prototype.postMessage;
      Worker.prototype.postMessage = function (mensaje) {
        if (!window.simularMotorBloqueado || mensaje.tipo !== "calcular")
          enviar.call(this, mensaje);
      };
    });
    const errores = [];
    const solicitudes = [];
    context.on("request", (solicitud) => {
      if (/^https?:/.test(solicitud.url())) solicitudes.push(solicitud.url());
    });
    page.on("pageerror", (error) => errores.push(error.message));
    page.on("dialog", (dialogo) => dialogo.accept());
    await page.goto(process.env.DIROPE_URL || local);
    await listo(page);
    assert.equal(await page.locator("#metodo option").count(), 15);
    assert.equal(await page.locator("#casos-calidad button").count(), 13);
    const oficiales = await page.locator("#casos-practica button").allTextContents();
    assert.equal(await page.locator("#casos-practica .numero-caso").count(), 7);
    assert.equal(await page.locator("#casos-practica .referencia-caso").count(), 7);
    assert.deepEqual(
      oficiales.map((nombre) => nombre.split(" · ")[0]),
      ["1", "2", "3", "4", "5", "6", "7"],
    );
    assert.deepEqual(
      oficiales.map((nombre) => nombre.split("Problema ")[1]),
      ["1.1", "1.5", "1.8", "1.9", "1.13", "1.17", "1.14"],
    );
    const extras = await page.locator("#casos-complementarios button").allTextContents();
    assert.deepEqual(
      extras.map((nombre) => nombre.split(" · ")[0]),
      ["8A", "8B", "9"],
    );
    const secciones = await page
      .locator("main > #practica, main > #complementarios, main > form")
      .evaluateAll((els) => els.map((el) => el.id));
    assert.deepEqual(secciones, ["practica", "complementarios", "calculadora"]);
    const origen = new URL(process.env.DIROPE_URL || local).origin;
    assert.ok(solicitudes.every((url) => url.startsWith(`${origen}/`)));
    const numeroSolicitudes = solicitudes.length;

    // Corregir un dato no debe ocultar los demás avisos mientras se escribe.
    await page.locator("#calcular").click();
    await page.locator("#entrada-antes-error").waitFor({ state: "visible" });
    assert.equal(
      await page.locator("#entrada-antes").evaluate((entrada) => {
        entrada.value = "120";
        entrada.dispatchEvent(new Event("input", { bubbles: true }));
        return !document.getElementById("entrada-despues-error").hidden;
      }),
      true,
      "La edición debe conservar el aviso del campo siguiente",
    );
    await page.locator("#entrada-antes-error").waitFor({ state: "hidden" });
    assert.match(await page.locator("#validacion").textContent(), /Revisa/);

    for (let indice = 0; indice < 15; indice++) {
      await page.locator("#metodo").selectOption({ index: indice });
      await page.locator("#cargar").click();
      await page.locator("#calcular").click();
      await page.locator("#resultado").waitFor({ state: "visible", timeout: 10000 });
      const informe = page.frameLocator("#informe");
      await informe.locator(".leyenda-formula").first().waitFor({ state: "visible" });
      const respuesta = informe.locator("#procedimiento .calculos .respuesta").first();
      assert.match(await respuesta.textContent(), /Resultado:.*\d/);
      assert.equal(
        await respuesta.evaluate(
          (el) =>
            el.ownerDocument.documentElement.scrollWidth <=
            el.ownerDocument.documentElement.clientWidth,
        ),
        true,
      );
      assert.equal(
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
        true,
      );
      if (indice >= 10) {
        assert.ok(await informe.locator("svg[role=img]").count());
        assert.ok(await informe.locator(".tabla-resultados tbody tr").count());
        await page.locator("#ver-graficos").click();
        await informe.locator("#resultados svg").first().waitFor({ state: "visible" });
        const [csv] = await Promise.all([
          page.waitForEvent("download"),
          page.locator("#descargar-csv").click(),
        ]);
        assert.match(await readFile(await csv.path(), "utf8"), /Sección,Fila,Dato,Valor,Unidad/);
      }
    }

    await comprobarTemas(page);

    // Las áreas recuperan el último método y sus entradas durante la sesión.
    await page.locator("#metodo").selectOption({ label: "Diagrama de Ishikawa" });
    await page.locator("#cargar").click();
    await page.locator("#entrada-efecto").fill("Retrasos del proceso de atención");
    await page.locator('#modulos button[data-modulo="capacidad"]').click();
    await page.locator('#modulos button[data-modulo="calidad"]').click();
    assert.equal(
      await page.locator("#metodo option:checked").textContent(),
      "Diagrama de Ishikawa",
    );
    assert.equal(
      await page.locator("#entrada-efecto").inputValue(),
      "Retrasos del proceso de atención",
    );
    assert.equal(
      await page.locator('#modulos button[data-modulo="calidad"]').getAttribute("aria-pressed"),
      "true",
    );
    assert.equal(await page.locator("#orientacion").isVisible(), true);
    assert.match(
      await page.locator("#orientacion-salida").textContent(),
      /no demuestra causalidad/,
    );

    // Las tablas de calidad permiten añadir, validar, corregir y quitar una fila.
    await page.locator("#metodo").selectOption({ label: "Gráfica p" });
    await page.locator("#cargar").click();
    await page.locator("#agregar").click();
    const ultima = page.locator("#filas fieldset").last();
    const defectos = ultima.getByLabel("No conformes", { exact: true });
    assert.equal(await defectos.evaluate((el) => el === document.activeElement), true);
    await defectos.fill("101");
    await ultima.getByLabel("Inspeccionados", { exact: true }).fill("100");
    await page.locator("#calcular").click();
    await ultima.getByText("Los no conformes no pueden superar los inspeccionados.").waitFor();
    await defectos.fill("1");
    await page.locator("#calcular").click();
    await page.locator("#resultado").waitFor({ state: "visible" });
    await ultima.locator(".quitar").click();
    const conservada = await page.locator("#filas fieldset").nth(2).elementHandle();
    await page
      .locator("#filas fieldset")
      .nth(2)
      .getByLabel("No conformes", { exact: true })
      .fill("999");
    await page.locator("#filas fieldset").nth(1).locator(".quitar").click();
    assert.equal(await conservada.evaluate((el) => el.isConnected), true);
    assert.equal(
      await page
        .locator("#filas fieldset")
        .nth(1)
        .getByLabel("No conformes", { exact: true })
        .inputValue(),
      "999",
    );
    await page.locator("#calcular").click();
    await page.locator("#entrada-insumos-1-no_conformes-error").waitFor({ state: "visible" });
    assert.equal(
      await page
        .locator("#entrada-insumos-1-no_conformes")
        .evaluate((el) => el === document.activeElement),
      true,
    );
    await page.locator("#entrada-insumos-1-no_conformes").fill("1");
    await page.locator("#calcular").click();
    await page.locator("#resultado").waitFor({ state: "visible" });
    assert.equal(
      await page.locator("#cantidad-filas").textContent(),
      `${await page.locator("#filas fieldset").count()} filas`,
    );

    await page
      .locator("#casos-practica")
      .getByRole("button", { name: /7.*Contratación o batidora/ })
      .click();
    assert.match(await page.locator("#nombre").inputValue(), /^7.*Problema 1.14$/);
    assert.match(await page.locator("#enunciado").inputValue(), /1\s875/);
    await page
      .locator("#casos-complementarios")
      .getByRole("button", { name: /9.*Mesa de ayuda/ })
      .click();
    assert.equal(await page.locator("#entrada-antes").inputValue(), "150");
    const placas = page
      .locator("#casos-complementarios")
      .getByRole("button", { name: /8A.*Calidad y productividad laboral/ });
    await placas.click();
    assert.match(await page.locator("#nombre").inputValue(), /Placas/);
    assert.match(await page.locator("#nota-texto").textContent(), /120 conformes/);
    const noConformes = page.locator("#entrada-defecto_antes");
    await noConformes.fill("2,5");
    await page.locator("#entrada-defecto_despues").focus();
    const error = page.locator("#entrada-defecto_antes-error");
    await error.waitFor({ state: "visible" });
    assert.match(await error.textContent(), /punto decimal/);
    await noConformes.fill("101");
    await page.locator("#calcular").click();
    await error.waitFor({ state: "visible" });
    assert.match(await error.textContent(), /entre 0 y 100/);
    assert.equal(await noConformes.evaluate((el) => el === document.activeElement), true);
    await noConformes.fill("4");
    await page.locator("#entrada-antes").fill("125");
    await page.locator("#calcular").click();
    await page
      .frameLocator("#informe")
      .getByText("120.000000 placas", { exact: false })
      .first()
      .waitFor();
    const [descarga] = await Promise.all([
      page.waitForEvent("download"),
      page.locator("#descargar-informe").click(),
    ]);
    assert.equal(descarga.suggestedFilename(), "DIROPE-informe.html");
    assert.match(await readFile(await descarga.path(), "utf8"), /120\.000000 placas/);
    await placas.click();
    assert.equal(await noConformes.inputValue(), "6");
    assert.equal(await page.locator("#entrada-antes").inputValue(), "800");

    await page.locator("#metodo").selectOption({ label: "Comparar alternativas" });
    await page.locator("#cargar").click();
    const primeraFila = await page.locator("#filas fieldset").first().elementHandle();
    await page.locator("#agregar").click();
    const filas = page.locator("#filas fieldset");
    assert.equal(await primeraFila.evaluate((fila) => fila.isConnected), true);
    assert.equal(
      await filas
        .last()
        .locator('input[id$="-nombre"]')
        .evaluate((el) => el === document.activeElement),
      true,
    );
    const cantidadFilas = await filas.count();
    await filas.last().locator(".quitar").click();
    assert.equal(await filas.count(), cantidadFilas - 1);
    await page.locator("#agregar").click();
    assert.equal(await filas.count(), cantidadFilas);
    await filas.last().getByLabel("Escenario", { exact: true }).selectOption("Alternativa 2");
    await page.locator("#calcular").click();
    await page.locator("#entrada-produccion_otra-error").waitFor({ state: "visible" });
    assert.match(
      await page.locator("#entrada-produccion_otra-error").textContent(),
      /Alternativa 2/,
    );
    assert.equal(
      await filas.last().getByText("Costo de una unidad.", { exact: false }).isVisible(),
      true,
    );
    assert.equal(
      solicitudes.length,
      numeroSolicitudes,
      "Calcular no debe generar solicitudes de red",
    );

    // Bloquear la respuesta, reiniciar durante el cálculo y volver a editar sin perder borradores.
    const produccionAlterna = page.locator("#entrada-produccion_otra");
    await produccionAlterna.fill("2,5");
    await page.evaluate(() => {
      window.simularMotorBloqueado = true;
    });
    await page.locator("#calcular").click();
    await page.locator("#refrescar").click();
    await listo(page);
    assert.equal(await produccionAlterna.inputValue(), "2,5");
    assert.equal(
      await filas.last().getByLabel("Escenario", { exact: true }).inputValue(),
      "Alternativa 2",
    );
    await placas.click();
    await noConformes.fill("4");
    await page.locator("#calcular").click();
    assert.match(await page.locator("#validacion").textContent(), /Calculando/);
    await page.clock.fastForward(31000);
    await page.locator("#reintentar").waitFor({ state: "visible" });
    assert.match(await page.locator("#estado").textContent(), /cálculo tardó demasiado/);
    await page.evaluate(() => {
      window.simularMotorBloqueado = false;
    });
    await page.locator("#reintentar").click();
    await listo(page);
    assert.equal(await noConformes.inputValue(), "4");
    await page.locator("#calcular").click();
    await page.frameLocator("#informe").locator(".leyenda-formula").first().waitFor();
    await page.locator("#metodo").selectOption({ label: "Comparar alternativas" });
    assert.equal(await produccionAlterna.inputValue(), "2,5");
    const preferencias = await context.newPage();
    preferencias.on("pageerror", (error) => errores.push(error.message));
    try {
      await preferencias.goto(process.env.DIROPE_URL || local);
      assert.equal(await preferencias.locator("#tema").inputValue(), "aurora");
      assert.equal(await preferencias.locator("html").getAttribute("data-tema"), "aurora");
      await preferencias.evaluate(() => localStorage.setItem("dirope-tema", "desconocido"));
      await preferencias.reload();
      assert.equal(await preferencias.locator("#tema").inputValue(), "claro");
      await preferencias.addInitScript(() => {
        Object.defineProperty(window, "localStorage", {
          get() {
            throw new DOMException("Almacenamiento bloqueado", "SecurityError");
          },
        });
      });
      await preferencias.reload();
      await preferencias.locator("#tema").selectOption("oscuro");
      assert.equal(await preferencias.locator("html").getAttribute("data-tema"), "oscuro");
      assert.equal(await preferencias.locator("#metodo option").count(), 15);
    } finally {
      await preferencias.close();
    }
    assert.deepEqual(errores, []);
    console.log(
      `${tipo}: 15 métodos, gráficos de calidad, CSV, práctica, validación, móvil, recuperación y tres temas con persistencia y contraste verificados.`,
    );
  } finally {
    await browser.close();
  }
}

servidor.listen(0, "127.0.0.1", async () => {
  try {
    const url = `http://127.0.0.1:${servidor.address().port}${prefijo}`;
    for (const tipo of (process.env.DIROPE_NAVEGADORES || "chromium").split(","))
      await probar(tipo, url);
  } catch (error) {
    console.error(error);
    process.exitCode = 1;
  } finally {
    servidor.close();
  }
});
