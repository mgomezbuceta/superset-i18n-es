// Recolector de textos visibles de una página de Superset (capa 6: cobertura de la interfaz).
//
// Uso: pega este fichero en la consola del navegador (o ejecútalo con la herramienta de tu automatización)
// con la sesión iniciada en la página que quieras revisar. Devuelve un JSON con los textos visibles
// y los atributos placeholder, title, aria-label y alt. Guarda un fichero por página y pásalos a
// scripts/cobertura_ui.py.
//
// No envía nada a ningún sitio: solo devuelve el resultado.
(() => {
  const textos = new Set();
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    const e = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && e.visibility !== 'hidden' && e.display !== 'none';
  };
  const limpiar = (t) => t.replace(/\s+/g, ' ').trim();

  for (const el of document.querySelectorAll('body *')) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'SVG', 'PATH'].includes(el.tagName.toUpperCase())) continue;
    if (!visible(el)) continue;
    // texto propio del elemento (nodos de texto directos), sin el de sus hijos
    const propio = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ');
    const t = limpiar(propio);
    if (t && t.length >= 2) textos.add(t);
    for (const attr of ['placeholder', 'title', 'aria-label', 'alt']) {
      const v = el.getAttribute && el.getAttribute(attr);
      if (v && limpiar(v).length >= 2) textos.add(limpiar(v));
    }
  }
  return JSON.stringify({ pagina: location.pathname, textos: [...textos] });
})();
