"use strict";

// Aplica la preferencia antes de dibujar la página, sin depender del motor de cálculo.
(() => {
  const colores = { claro: "#f1f5fa", oscuro: "#0c1424", aurora: "#edeafa" };
  const clave = "dirope-tema";
  let tema = "claro";
  try {
    const guardado = localStorage.getItem(clave);
    if (Object.hasOwn(colores, guardado)) tema = guardado;
  } catch {
    // En navegación con almacenamiento bloqueado, el selector sigue funcionando.
  }

  function aplicar(valor) {
    tema = Object.hasOwn(colores, valor) ? valor : "claro";
    document.documentElement.dataset.tema = tema;
    document.querySelector('meta[name="theme-color"]').content = colores[tema];
  }

  aplicar(tema);
  document.addEventListener("DOMContentLoaded", () => {
    const selector = document.getElementById("tema");
    selector.value = tema;
    selector.addEventListener("change", () => {
      aplicar(selector.value);
      try {
        localStorage.setItem(clave, tema);
      } catch {
        // La preferencia se mantiene durante esta visita aunque no pueda guardarse.
      }
    });
  });
})();
