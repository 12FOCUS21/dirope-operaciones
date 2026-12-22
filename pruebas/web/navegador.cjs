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
    assert.deepEqual(errores, []);
    console.log(
      `${tipo}: 15 métodos, gráficos de calidad, CSV, práctica, validación, móvil y recuperación verificados.`,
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
