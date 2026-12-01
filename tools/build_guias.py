"""Genera las guias de ordenfinanciero.com (SEO, 14/09/2026).

Fuente: tools/guias/<slug>.html. La primera linea es un comentario con los
metadatos en JSON; el resto es el cuerpo de la guia en HTML.
Salida: guias/<slug>.html, guias/index.html y sitemap.xml completo.

    python tools/build_guias.py

tools/ no se publica (.vercelignore); lo publicado es solo lo generado.
"""
import html
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools' / 'guias'
OUT = ROOT / 'guias'
BASE = 'https://ordenfinanciero.com'
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
         'septiembre', 'octubre', 'noviembre', 'diciembre']

# Mismo codigo de GA4 y mismos tokens que privacidad.html: una sola fuente.
PRIV = (ROOT / 'privacidad.html').read_text(encoding='utf-8')
GA = re.search(r'(?s)<!-- Medicion: Google.*?</script>', PRIV).group(0)
# Pixel de Meta (16/09/2026): el codigo base y el noscript tambien salen de privacidad.html.
PIXEL = re.search(r'(?s)<!-- Medicion: Pixel de Meta.*?</script>', PRIV).group(0)
PIXEL_NOSCRIPT = re.search(r'<noscript><img[^>]*facebook\.com/tr[^>]*></noscript>', PRIV).group(0)
# Eventos ViewContent del pixel por guia: slug -> content_name.
VIEW_CONTENT = {'punto-de-equilibrio': 'guia_punto_equilibrio'}
TOKENS = re.search(r'(?s)<style>\s*(@font-face.*?:root \{.*?\})', PRIV).group(1)
BRAND = re.search(r'(?s)<a href="/" class="brand">.*?</a>', PRIV).group(0)
BRAND = BRAND.replace('</span>ordenfinanciero<span class="dot">.</span></a>', '</span><span class="brand-name">ordenfinanciero<span class="dot">.</span></span></a>')
assert 'brand-name' in BRAND, 'Cambió la marca de privacidad.html'

CSS = TOKENS + """
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: 'Inter', system-ui, sans-serif; font-size: var(--fs-base); line-height: 1.7; color: var(--tinta); background: var(--bg); }
  /* Barra copiada de la home (index.html, 16/09/2026, pedido del dueño): tira navy-2 de 76 px fija arriba,
     marca | links centrados | botón; hasta 1099 px los links van a un menú de tres líneas. */
  header { position: sticky; top: 0; z-index: 100; background: #143C8C; height: 76px; display: flex; align-items: center; }
  .head-in { width: 100%; max-width: max(1120px, var(--ancho)); margin: 0 auto; padding: 0 var(--s-5); display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: var(--s-6); }
  .brand { display: inline-flex; align-items: center; gap: var(--s-3); text-decoration: none; }
  .brand-mark { width: 42px; height: 42px; border-radius: var(--r-lg); background: var(--marca); display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  .brand-mark svg { width: 22px; height: 22px; display: block; }
  .brand-name { font-size: var(--fs-h3); font-weight: 600; letter-spacing: -0.01em; color: var(--w); line-height: 1; }
  .dot { color: var(--marca); }
  .head-links { display: flex; align-items: center; justify-content: center; gap: var(--s-2); }
  .head-links a { font-size: var(--fs-base); font-weight: 500; padding: var(--s-2) var(--s-3); border-radius: var(--r); color: rgba(255,255,255,0.92); text-decoration: none; transition: background var(--t-instante); }
  .head-links a:hover { color: var(--w); background: rgba(255,255,255,0.10); }
  .head-right { display: flex; align-items: center; justify-content: flex-end; gap: var(--s-2); }
  .head-cta { display: inline-flex; align-items: center; justify-content: center; min-height: 48px; padding: var(--s-3) var(--s-5); border-radius: var(--r); border: 1.5px solid var(--marca); background: var(--marca); color: var(--w); font-size: var(--fs-base); font-weight: 600; text-decoration: none; white-space: nowrap; transition: background var(--t-instante); }
  .head-cta:hover { background: var(--marca-hover); border-color: var(--marca-hover); }
  .head-burger { display: none; }
  .head-menu[hidden] { display: none; }
  @media (max-width: 1099px) {
    .head-in { grid-template-columns: auto auto; justify-content: space-between; }
    .head-links { display: none; }
    .head-burger { display: inline-flex; align-items: center; justify-content: center; width: 44px; height: 44px; padding: 0; border: 1.5px solid rgba(255,255,255,0.20); border-radius: var(--r); background: transparent; color: var(--w); cursor: pointer; }
    .head-burger:hover { background: rgba(255,255,255,0.10); border-color: rgba(255,255,255,0.92); }
    .head-burger svg { width: 22px; height: 22px; }
    .head-burger .ico-cerrar { display: none; }
    .head-burger[aria-expanded="true"] .ico-abrir { display: none; }
    .head-burger[aria-expanded="true"] .ico-cerrar { display: block; }
    .head-menu { position: absolute; top: 100%; left: 0; right: 0; display: flex; flex-direction: column; padding: var(--s-2) var(--s-4) var(--s-4); background: #143C8C; border-top: 1px solid rgba(255,255,255,0.10); box-shadow: 0 12px 24px rgba(0,0,0,0.25); }
    .head-menu a { display: flex; align-items: center; min-height: 48px; padding: 0 var(--s-2); border-bottom: 1px solid rgba(255,255,255,0.10); color: rgba(255,255,255,0.92); font-size: var(--fs-lead); font-weight: 500; text-decoration: none; }
    .head-menu a:last-child { border-bottom: 0; }
    .head-menu a:hover { color: var(--w); background: rgba(255,255,255,0.10); }
  }
  @media (max-width: 960px) {
    header { height: 64px; }
    .brand-mark { width: 36px; height: 36px; border-radius: var(--r); }
    .brand-mark svg { width: 18px; height: 18px; }
    .brand-name { font-size: var(--fs-lead); }
    .head-cta { min-height: 44px; padding: var(--s-2) var(--s-4); font-size: var(--fs-sm); }
  }
  @media (max-width: 640px) {
    .brand-name { display: none; }
    .head-in { padding: 0 var(--s-3); gap: var(--s-2); }
    .head-cta { padding: var(--s-2) var(--s-3); }
  }
  main { max-width: 720px; margin: 0 auto; padding: var(--s-6) var(--s-5) var(--s-7); }
  .migas { font-size: var(--fs-sm); color: var(--tinta-3); margin-bottom: var(--s-5); }
  .migas a { color: var(--tinta-3); }
  .eyebrow { font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: var(--marca); margin-bottom: var(--s-3); }
  h1 { font-size: var(--fs-h2); font-weight: 600; color: var(--navy); line-height: 1.15; letter-spacing: -0.02em; margin-bottom: var(--s-4); }
  h2 { font-size: var(--fs-h3); font-weight: 600; color: var(--navy); line-height: 1.3; margin: var(--s-6) 0 var(--s-3); }
  h3 { font-size: var(--fs-lead); font-weight: 600; color: var(--navy); margin: var(--s-5) 0 var(--s-2); }
  p, li { color: var(--tinta-2); }
  article p, article ul, article ol { margin-bottom: var(--s-3); }
  article li { margin-bottom: var(--s-2); }
  ul, ol { padding-left: var(--s-5); }
  strong { color: var(--tinta); font-weight: 600; }
  a { color: var(--marca); }
  .bajada { font-size: var(--fs-lead); }
  .autor { font-size: var(--fs-sm); color: var(--tinta-3); margin-top: var(--s-4); padding-bottom: var(--s-5); margin-bottom: var(--s-5); border-bottom: 1px solid var(--borde); }
  .formula { background: var(--lienzo); border-left: 3px solid var(--marca); border-radius: var(--r); padding: var(--s-3) var(--s-4); margin: var(--s-4) 0; font-weight: 600; color: var(--navy); }
  /* Fórmula como en un libro (16/09/2026): ecuación con raya de fracción y siglas, referencias abajo */
  .ecuacion { background: var(--lienzo); border-left: 3px solid var(--marca); border-radius: var(--r); padding: var(--s-4) var(--s-5); margin: var(--s-4) 0; }
  .ec-t { font-size: var(--fs-sm); font-weight: 600; color: var(--navy); margin: var(--s-3) 0 0 !important; }
  .ec-t:first-child { margin-top: 0 !important; }
  .ec-linea { font-family: 'Cambria Math', Cambria, 'STIX Two Math', 'Times New Roman', Georgia, serif; font-size: 1.45em; line-height: 1.2; color: var(--navy); display: flex; flex-wrap: wrap; align-items: center; column-gap: 0.28em; row-gap: var(--s-2); margin: var(--s-2) 0 var(--s-3); overflow-x: auto; }
  .ec-v { font-style: italic; white-space: nowrap; }
  .ec-n { white-space: nowrap; }
  .ec-op { padding-left: 0.1em; }
  .ec-g { display: inline-flex; align-items: center; column-gap: 0.28em; min-width: 0; }
  .ec-p { font-style: normal; }
  .ec-frac { display: inline-flex; flex-direction: column; align-items: stretch; text-align: center; vertical-align: middle; }
  .ec-w { font-family: 'Inter', system-ui, sans-serif; font-size: 0.8em; font-weight: 600; }
  .ec-num, .ec-den { display: flex; flex-wrap: wrap; justify-content: center; align-items: center; column-gap: 0.28em; padding: 0.08em 0.3em; }
  .ec-frac { max-width: 100%; }
  .ec-linea:has(.ec-w) { font-size: 1.3em; row-gap: 4px; }
  .ec-num { border-bottom: 1.5px solid currentColor; }
  .ec-frac .ec-frac { font-size: 0.85em; }
  .ec-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  .ec-ref { display: grid; grid-template-columns: max-content 1fr; column-gap: var(--s-4); row-gap: 4px; margin: 0; padding-top: var(--s-3); border-top: 1px solid var(--borde); font-size: var(--fs-sm); line-height: 1.45; }
  .ec-ref > div { display: contents; }
  .ec-ref dt { font-family: 'Cambria Math', Cambria, 'STIX Two Math', 'Times New Roman', Georgia, serif; font-style: italic; font-size: 1.1em; color: var(--navy); }
  .ec-ref dd { margin: 0; color: var(--tinta-2); }
  .ec-u { color: var(--tinta-3); }
  .ec-u::before { content: "· "; }
  .tabla { overflow-x: auto; margin: var(--s-4) 0; }
  table { border-collapse: collapse; width: 100%; font-size: var(--fs-sm); }
  .tabla table:has(tr > :nth-child(4)) { min-width: 520px; }
  th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--borde); color: var(--tinta-2); }
  th { color: var(--navy); font-weight: 600; background: var(--lienzo); }
  .n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  th.n { white-space: normal; }
  td code { overflow-wrap: anywhere; }
  tr.total td { font-weight: 600; color: var(--navy); }
  .nota { font-size: var(--fs-sm); color: var(--tinta-3); }
  .grafico { margin: var(--s-4) 0; padding: var(--s-4); background: var(--lienzo); border-radius: var(--r-lg); }
  .grafico svg { display: block; width: 100%; height: auto; font-family: 'Inter', system-ui, sans-serif; }
  .cta { margin: var(--s-7) 0 var(--s-6); background: var(--navy); border-radius: var(--r-lg); padding: var(--s-6) var(--s-5); }
  .cta p { color: rgba(255,255,255,0.88); }
  .cta .cta-t { font-size: var(--fs-h3); font-weight: 600; line-height: 1.3; color: var(--w); margin-bottom: var(--s-2); }
  .btn { display: inline-flex; align-items: center; gap: 10px; min-height: 44px; padding: var(--s-3) var(--s-5); border-radius: var(--r); background: var(--marca); color: var(--w); font-weight: 600; text-decoration: none; margin-top: var(--s-4); transition: background var(--t-instante); }
  .btn:hover { background: var(--marca-hover); }
  .lista-guias { list-style: none; padding: 0; }
  .lista-guias li { border: 1px solid var(--borde); border-radius: var(--r-lg); padding: var(--s-4) var(--s-5); margin-bottom: var(--s-3); }
  .lista-guias a { font-weight: 600; font-size: var(--fs-lead); text-decoration: none; line-height: 1.4; }
  .lista-guias p { margin-top: var(--s-2); font-size: var(--fs-sm); }
  /* Paleta oficial de la home (14/09/2026): azul marca para acción, navy para fondos oscuros,
     lima solo en toques chicos sobre fondos oscuros (nunca sobre claro ni en botones). */
  :root { --navy-2: #143C8C; --secondary-dark: #A3ADC2; --lienzo-2: #F0F1F2; --seleccion-bg: #E9F2FF; --lima: #A3E635; --w-08: rgba(255,255,255,0.08); --w-18: rgba(255,255,255,0.18); --w-72: rgba(255,255,255,0.72); --w-88: rgba(255,255,255,0.88); }
  html { scroll-behavior: smooth; }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
  body:has(main.ancho) { background: var(--lienzo); }
  main.ancho { max-width: var(--ancho); }
  .circulos { position: absolute; width: 320px; height: 320px; right: -80px; top: -90px; color: var(--w); opacity: 0.06; pointer-events: none; }
  /* Fondos navy: portada del índice y cabecera de cada guía */
  .portada, .guia-cab { position: relative; overflow: hidden; background: var(--navy); border-radius: var(--r-lg); padding: var(--s-6) var(--s-5); color: var(--w); }
  .portada > :not(.circulos), .guia-cab > :not(.circulos) { position: relative; }
  .portada .migas, .guia-cab .migas { color: var(--secondary-dark); }
  .portada .migas a, .guia-cab .migas a { color: var(--w); }
  .portada .eyebrow { display: inline-flex; align-items: center; gap: var(--s-2); color: var(--w-72); }
  .punto { width: 6px; height: 6px; border-radius: 50%; background: var(--lima); flex-shrink: 0; }
  .guia-cab .eyebrow { color: var(--lima); }
  .portada h1, .guia-cab h1 { color: var(--w); max-width: 780px; }
  .portada h1 em { font-style: normal; color: var(--lima); }
  .portada .bajada, .guia-cab .bajada { color: var(--w-88); max-width: 700px; }
  .portada .autor, .guia-cab .autor { color: var(--secondary-dark); border-bottom-color: var(--w-18); }
  .portada .autor a, .guia-cab .autor a { color: var(--w); }
  .guia-cab .autor { border-bottom: 0; padding-bottom: 0; margin-bottom: 0; }
  .guia-cab { margin-bottom: var(--s-6); }
  /* Pastillas blancas translúcidas: atajos de la portada y chips de la cabecera */
  .atajos-t { font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--secondary-dark); margin-bottom: var(--s-2); }
  .atajos { display: flex; flex-wrap: wrap; gap: var(--s-2); }
  .atajos a { display: inline-flex; align-items: center; gap: var(--s-2); min-height: 44px; padding: 0 var(--s-4) 0 7px; border-radius: 999px; background: var(--w-08); border: 1px solid var(--w-18); color: var(--w); font-size: var(--fs-sm); font-weight: 600; text-decoration: none; transition: background var(--t-instante); }
  .atajos a:hover { background: var(--w-18); }
  .atajos .n-mini { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; border-radius: 999px; background: var(--w-18); font-size: var(--fs-meta); }
  .guia-cab .meta { margin-top: var(--s-3); }
  .guia-cab .meta span { background: var(--w-08); border: 1px solid var(--w-18); color: var(--w); }
  /* Índice: grupos por problema */
  .problema { margin-top: var(--s-7); scroll-margin-top: calc(76px + var(--s-5)); }
  .problema-cab { display: flex; gap: var(--s-4); align-items: flex-start; margin-bottom: var(--s-4); }
  .problema-num { font-size: 44px; font-weight: 600; line-height: 1; color: var(--marca); letter-spacing: -0.02em; min-width: 32px; }
  .problema-cab h2 { margin: 2px 0 4px; color: var(--navy); }
  .problema-cab p { color: var(--tinta-2); }
  .tarjetas { list-style: none; padding: 0; display: grid; gap: var(--s-3); grid-template-columns: repeat(auto-fill, minmax(min(300px, 100%), 1fr)); }
  .tarjetas a { display: flex; flex-direction: column; gap: var(--s-2); height: 100%; padding: var(--s-5); background: var(--w); border: 1px solid var(--borde); border-radius: var(--r-lg); text-decoration: none; transition: border-color var(--t-instante), transform var(--t-instante); }
  .tarjetas a:hover { border-color: var(--marca); transform: translateY(-2px); }
  .tarjetas .ico { width: 40px; height: 40px; border-radius: var(--r); background: var(--seleccion-bg); color: var(--marca); display: inline-flex; align-items: center; justify-content: center; margin-bottom: 4px; }
  .tarjetas .ico svg { width: 20px; height: 20px; }
  .tarjetas strong { color: var(--navy); font-size: var(--fs-lead); font-weight: 600; line-height: 1.35; transition: color var(--t-instante); }
  .tarjetas a:hover strong { color: var(--marca); }
  .tarjetas .desc { color: var(--tinta-2); font-size: var(--fs-sm); line-height: 1.55; }
  .meta { display: flex; flex-wrap: wrap; gap: var(--s-2); margin-top: auto; padding-top: var(--s-2); }
  .meta span { font-size: var(--fs-meta); font-weight: 600; color: var(--tinta-2); background: var(--lienzo-2); border-radius: 999px; padding: 2px 10px; }
  @media (prefers-reduced-motion: reduce) { .tarjetas a:hover { transform: none; } }
  @media (max-width: 640px) { .problema-num { font-size: 34px; min-width: 24px; } .problema-cab { gap: var(--s-3); } }
  .cifras { color: var(--w-88); font-size: var(--fs-sm); margin-top: var(--s-2); }
  .cifras strong { color: var(--w); }
  .buscador { margin-top: var(--s-5); max-width: 560px; }
  .buscador label { display: block; font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--secondary-dark); margin-bottom: var(--s-2); }
  .buscador input { width: 100%; min-height: 48px; padding: 0 var(--s-4); border: 0; border-radius: var(--r); font: inherit; font-size: var(--fs-base); color: var(--tinta); background: var(--w); }
  .buscador input:focus-visible { outline: 3px solid var(--w); outline-offset: 2px; }
  /* Portada en dos columnas (14/09/2026, Manu: "esta todo muy sobre la
     izquierda"): texto a la izquierda; a la derecha un panel con los cuatro
     problemas apilados y el buscador. Debajo de 1024 px se apila como antes. */
  .atajo-txt { flex: 1; }
  .atajos .flecha { display: none; }
  @media (min-width: 1024px) {
    .portada { padding: var(--s-7) var(--s-6); }
    .portada-grid { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(360px, 1fr); gap: var(--s-7); align-items: center; }
    .portada .autor { border-bottom: 0; padding-bottom: 0; margin-bottom: 0; }
    /* Fondo solido (navy-2): translucido dejaba ver los circulos de atras. */
    .portada-panel { background: var(--navy-2); border: 1px solid var(--w-18); border-radius: var(--r-lg); padding: var(--s-5); }
    .portada-panel .atajos { flex-direction: column; flex-wrap: nowrap; }
    .portada-panel .atajos a { width: 100%; min-height: 52px; border-radius: var(--r); padding: 0 var(--s-4) 0 var(--s-2); background: var(--w-08); font-size: var(--fs-base); }
    .portada-panel .atajos a:hover { background: var(--w-18); }
    .portada-panel .atajos .flecha { display: inline; color: var(--w-72); font-weight: 600; transition: transform var(--t-instante); }
    .portada-panel .atajos a:hover .flecha { transform: translateX(3px); }
    .portada-panel .buscador { max-width: none; }
  }
  .sin-resultados { margin-top: var(--s-6); padding: var(--s-5); background: var(--w); border: 1px solid var(--borde); border-radius: var(--r-lg); }
  /* Banda azul marca al cierre, como .cta-final de la home: título lima (26 px a 600, texto grande) y botón blanco */
  .cta { background: var(--marca); }
  .cta p { color: var(--w); }
  .cta .cta-t { font-size: 26px; font-weight: 600; line-height: 1.2; letter-spacing: -0.01em; color: var(--lima); }
  .cta .btn { background: var(--w); color: var(--marca); }
  .cta .btn:hover { background: var(--seleccion-bg); }
  main.ancho .cta { text-align: center; padding: var(--s-7) var(--s-5); }
  main.ancho .cta .cta-t { font-size: clamp(26px, 3vw, 34px); text-wrap: balance; }
  /* Página de guía */
  main.guia { max-width: var(--ancho); }
  .guia-cuerpo { display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: var(--s-7); align-items: start; }
  .guia-principal { min-width: 0; max-width: var(--lectura); }
  .indice-guia { position: sticky; top: calc(76px + var(--s-5)); border-left: 1px solid var(--borde); }
  .indice-guia p, .resumen p { font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: var(--s-2); }
  .indice-guia p { color: var(--tinta-3); padding-left: var(--s-4); }
  .indice-guia ol, .indice-movil ol { list-style: none; padding: 0; }
  .indice-guia li { margin-bottom: 6px; }
  .indice-guia a, .indice-movil a { color: var(--tinta-2); font-size: var(--fs-sm); line-height: 1.4; text-decoration: none; display: block; }
  .indice-guia a { padding-left: var(--s-4); margin-left: -1px; border-left: 2px solid transparent; }
  .indice-guia a:hover, .indice-movil a:hover { color: var(--marca); }
  .indice-guia a.activo { color: var(--marca); border-left-color: var(--marca); font-weight: 600; }
  .indice-movil { display: none; }
  /* Llamado al diagnóstico en el medio de una guía (16/09/2026, pedido del dueño): quien llega desde un
     anuncio en el celular muchas veces no baja hasta la banda final. Caja clara, para no competir con ella. */
  .cta-medio { background: var(--seleccion-bg); border-radius: var(--r-lg); padding: var(--s-5); margin: var(--s-6) 0; }
  .cta-medio .cta-medio-t { font-size: var(--fs-h3); font-weight: 600; line-height: 1.3; color: var(--navy); margin-bottom: var(--s-2); }
  .cta-medio p { color: var(--tinta); }
  .cta-medio .btn { margin-top: var(--s-4); }
  .resumen { background: var(--lienzo); border-left: 4px solid var(--marca); border-radius: var(--r); padding: var(--s-4) var(--s-5); margin-bottom: var(--s-6); }
  .resumen p { color: var(--marca); }
  .resumen ul { padding-left: var(--s-5); }
  .resumen li { color: var(--tinta); margin-bottom: 6px; }
  article h2 { scroll-margin-top: calc(76px + var(--s-5)); }
  .caja-autor { display: flex; gap: var(--s-4); align-items: flex-start; border: 1px solid var(--borde); border-radius: var(--r-lg); padding: var(--s-5); margin-top: var(--s-7); }
  .caja-autor > div { flex: 1; min-width: 0; }
  .caja-autor > img { width: 72px; height: 72px; border-radius: 999px; object-fit: cover; object-position: top; background: var(--lienzo); flex-shrink: 0; }
  .caja-autor strong { color: var(--navy); display: block; }
  .caja-autor p { font-size: var(--fs-sm); margin-top: 4px; }
  .formacion { margin-top: var(--s-3); padding-top: var(--s-3); border-top: 1px solid var(--borde-soft); }
  .caja-autor .formacion-titulo { font-size: 10px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--tinta-3); margin: 0 0 var(--s-2); }
  .formacion ul { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--s-3); }
  .formacion li { display: flex; flex-direction: column; gap: 4px; }
  .formacion .logo { height: 17px; display: flex; align-items: center; }
  .formacion .logo img { width: auto; max-width: 100%; opacity: 0.9; }
  .formacion li > span:last-child { font-size: 10px; line-height: 1.35; color: var(--tinta-3); }
  @media (max-width: 640px) {
    .caja-autor { display: grid; grid-template-columns: 56px 1fr; column-gap: var(--s-3); padding: var(--s-4); }
    .caja-autor > img { width: 56px; height: 56px; }
    .caja-autor > div { display: contents; }
    .caja-autor strong { align-self: center; }
    .caja-autor p, .formacion { grid-column: 1 / -1; }
    .caja-autor > div > p { margin-top: 4px; }
    .formacion ul { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s-3); }
  }
  .seguir { margin-top: var(--s-7); }
  .lista-calc { list-style: none; padding: 0; display: flex; flex-wrap: wrap; gap: var(--s-2); }
  .lista-calc a { display: inline-block; padding: var(--s-2) var(--s-4); background: var(--w); border: 1px solid var(--borde); border-radius: 999px; text-decoration: none; font-weight: 600; }
  .lista-calc a:hover { border-color: var(--marca); color: var(--marca); }
  .calc-aparte { margin-top: var(--s-5); font-size: var(--fs-sm); }
  .seguir h2 { margin: 0 0 var(--s-3); }
  @media (max-width: 900px) {
    .guia-cuerpo { grid-template-columns: 1fr; }
    .indice-guia { display: none; }
    .indice-movil { display: block; border: 1px solid var(--borde); border-radius: var(--r-lg); padding: 0 var(--s-4); margin-bottom: var(--s-5); }
    .indice-movil summary { min-height: 48px; display: flex; align-items: center; font-weight: 600; color: var(--navy); cursor: pointer; }
    .indice-movil ol { padding-bottom: var(--s-3); }
    .indice-movil li { padding: 6px 0; border-top: 1px solid var(--borde); }
  }
  footer { background: var(--navy-900); padding: var(--s-6) var(--s-5); font-size: var(--fs-sm); }
  .foot-in { max-width: calc(var(--ancho) - 2 * var(--s-5)); margin: 0 auto; display: flex; flex-wrap: wrap; gap: var(--s-3) var(--s-5); justify-content: space-between; color: rgba(255,255,255,0.75); }
  .foot-in nav { display: flex; flex-wrap: wrap; gap: var(--s-2) var(--s-5); }
  .foot-in a { color: var(--w); text-decoration: none; }
  .foot-in .foot-ig { display: inline-flex; align-items: center; gap: 6px; }
  .foot-in .foot-ig svg { width: 16px; height: 16px; }
  :focus-visible { outline: 2px solid var(--marca); outline-offset: 2px; }
  /* Descarga a cambio del WhatsApp (DESCARGAS): caja --seleccion-bg, formulario en tarjeta blanca,
     botón azul marca con texto blanco. Sin lima: la caja es clara. */
  :root { --riesgo: #C5311A; }
  /* Caja de descarga (16/09/2026, rediseño pedido por Manu: "le falta diseño"). Navy como la
     portada, etiqueta en lima, vista previa con aspecto de planilla de Excel y formulario en
     tarjeta blanca. Lima solo sobre navy; el botón sigue en azul marca. */
  .descarga { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); grid-template-areas: 'arriba form' 'abajo form'; column-gap: var(--s-6); row-gap: var(--s-4); align-items: start; background: var(--navy); color: var(--w); border-radius: var(--r-lg); padding: var(--s-6); margin: var(--s-7) 0; }
  .descarga-arriba { grid-area: arriba; min-width: 0; }
  .descarga-abajo { grid-area: abajo; min-width: 0; }
  .descarga-form { grid-area: form; align-self: center; min-width: 0; }
  @media (max-width: 860px) { .descarga { grid-template-columns: minmax(0, 1fr); grid-template-areas: 'arriba' 'form' 'abajo'; row-gap: var(--s-5); padding: var(--s-5); } }
  .descarga-tipo { display: inline-flex; align-items: center; gap: var(--s-2); font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #A3E635; margin-bottom: var(--s-2); }
  .descarga-tipo svg { width: 16px; height: 16px; }
  article .descarga .descarga-t { font-size: clamp(22px, 2.4vw, 28px); line-height: 1.2; color: var(--w); margin: 0 0 var(--s-2); letter-spacing: -0.01em; }
  article .descarga .descarga-linea { color: rgba(255,255,255,0.82); margin-bottom: 0; }
  .descarga-hoja { background: var(--w); border-radius: var(--r); overflow: hidden; font-size: var(--fs-meta); line-height: 1.4; font-variant-numeric: tabular-nums; box-shadow: 0 2px 8px rgba(0,0,0,0.18); color: var(--tinta); }
  .descarga-hoja .barra { display: flex; align-items: center; gap: 6px; background: #1E6C41; color: var(--w); padding: 6px 10px; font-size: 11.5px; font-weight: 600; }
  .descarga-hoja .barra i { width: 8px; height: 8px; border-radius: 50%; background: rgba(255,255,255,0.38); flex-shrink: 0; }
  .descarga-hoja .barra span { margin-left: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .descarga-hoja .fila { display: grid; grid-template-columns: 26px minmax(0, 1fr) 62px 112px; }
  .descarga-hoja .fila span { padding: 5px 8px; border-bottom: 1px solid var(--borde); border-left: 1px solid var(--borde); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--tinta); }
  .descarga-hoja .fila span:nth-child(n+3) { text-align: right; }
  .descarga-hoja .fila span:first-child { border-left: 0; background: var(--lienzo-2); color: var(--tinta-3); text-align: center; padding: 5px 0; }
  .descarga-hoja .letras span { background: var(--lienzo-2); color: var(--tinta-3); text-align: center !important; padding: 3px 8px; }
  .descarga-hoja .cab span:not(:first-child) { background: var(--navy); color: var(--w); font-weight: 600; }
  .descarga-hoja .total span:not(:first-child) { color: var(--navy); font-weight: 600; background: #E9F2FF; }
  .descarga-hoja .pestanas { display: flex; padding: 0 6px; background: var(--lienzo-2); border-top: 1px solid var(--borde); overflow: hidden; }
  .descarga-hoja .pestanas span { padding: 5px 10px; color: var(--tinta-2); white-space: nowrap; border-right: 1px solid var(--borde); }
  .descarga-hoja .pestanas .on { background: var(--w); color: #1E6C41; font-weight: 600; box-shadow: inset 0 -2px 0 #1E6C41; }
  article ul.descarga-trae { list-style: none; padding: 0; margin: var(--s-4) 0 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr)); gap: 6px var(--s-4); }
  article .descarga .descarga-trae li { font-size: var(--fs-sm); line-height: 1.45; margin: 0; padding-left: 22px; position: relative; color: rgba(255,255,255,0.88); }
  .descarga-trae li::before { content: ""; position: absolute; left: 2px; top: 5px; width: 12px; height: 7px; border-left: 2px solid #93C5FD; border-bottom: 2px solid #93C5FD; transform: rotate(-45deg); }
  .descarga-form { background: var(--w); color: var(--tinta); border-radius: var(--r-lg); padding: var(--s-5); }
  article .descarga .form-t { font-size: var(--fs-lead); font-weight: 600; color: var(--navy); margin: 0 0 4px; }
  article .descarga .form-sub { font-size: var(--fs-sm); color: var(--tinta-2); margin: 0 0 var(--s-4); }
  .descarga-form label { display: block; font-size: var(--fs-sm); font-weight: 600; color: var(--navy); margin-bottom: 6px; }
  .descarga-form input[type="tel"] { width: 100%; min-height: 50px; padding: 0 var(--s-3); border: 1px solid rgba(11,18,14,0.28); border-radius: var(--r); font: inherit; font-size: 17px; color: var(--tinta); background: var(--w); }
  .descarga-form input[type="tel"]:focus-visible { outline: 2px solid var(--marca); outline-offset: 1px; border-color: var(--marca); }
  .descarga-form input[aria-invalid="true"] { border-color: var(--riesgo); }
  /* WhatsApp con país (14/10/2026), igual que el diagnóstico: selector corto "AR +54" + número.
     El select real ocupa la caja, invisible: teclado, lector de pantalla y lista nativa del celular. */
  .descarga-form .wa-campo { display: flex; gap: var(--s-2); }
  .descarga-form .wa-campo input[type="tel"] { flex: 1; min-width: 0; }
  .descarga-form .wa-pais { position: relative; flex: none; display: flex; align-items: center; gap: 4px; min-height: 50px; padding: 0 6px 0 10px; border: 1px solid rgba(11,18,14,0.28); border-radius: var(--r); background: var(--w); color: var(--tinta); font-size: 17px; font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .descarga-form .wa-pais svg { width: 14px; height: 14px; color: var(--tinta-2); }
  .descarga-form .wa-pais select { position: absolute; inset: 0; width: 100%; opacity: 0; cursor: pointer; font-size: 16px; }
  .descarga-form .wa-pais:hover { border-color: var(--tinta-2); }
  .descarga-form .wa-pais:focus-within { outline: 2px solid var(--marca); outline-offset: 1px; border-color: var(--marca); }
  /* Celular angosto (360-420 px): un poco menos de margen para que el número entre entero */
  @media (max-width: 420px) { .descarga, .descarga-form { padding: var(--s-4); } }
  article .descarga-hint { font-size: var(--fs-meta); color: var(--tinta-2); margin: 6px 0 0; }
  article .descarga-error { font-size: var(--fs-sm); color: var(--riesgo); font-weight: 600; margin: 6px 0 0; }
  article .descarga-error:empty { display: none; }
  /* Con error, un solo mensaje debajo del campo: el error */
  .descarga-campos:has(.descarga-error:not(:empty)) .descarga-hint { display: none; }
  .campo-extra { position: absolute; left: -9999px; width: 1px; height: 1px; overflow: hidden; }
  .descarga-btn { display: inline-flex; align-items: center; justify-content: center; gap: var(--s-2); width: 100%; min-height: 52px; margin-top: var(--s-4); padding: 0 var(--s-5); border: 0; border-radius: var(--r); background: var(--marca); color: var(--w); font: inherit; font-size: var(--fs-base); font-weight: 600; white-space: nowrap; text-decoration: none; cursor: pointer; transition: background var(--t-instante); }
  .descarga-btn:hover { background: var(--marca-hover); }
  .descarga-btn:focus-visible { outline: 3px solid var(--navy); outline-offset: 2px; }
  .descarga-btn[disabled] { opacity: 0.75; cursor: progress; }
  article .descarga-priv { font-size: var(--fs-meta); color: var(--tinta-2); margin: var(--s-3) 0 0; line-height: 1.5; text-align: center; }
  article .descarga-listo { margin: 0; }
  article .descarga-listo:empty { display: none; }
  .descarga-listo { font-size: var(--fs-sm); color: var(--tinta); }
  .descarga-listo strong { display: block; font-size: var(--fs-lead); color: var(--navy); margin-bottom: 4px; }
  .descarga-listo a:not(.descarga-btn) { font-weight: 600; }
  /* Escala para pantallas grandes (14/09/2026, Manu: "se ve un poco estrecho").
     Mismos cuatro escalones que la home: crecen a la vez el ancho de header,
     contenido y footer, y la letra. La columna de lectura de cada guia crece
     menos, para que las lineas no pasen de ~75 caracteres.
     26/10/2026 (Manu: "se ve un poco angosta"): desde 1400 px la columna de lectura
     llena el ancho hasta el indice (antes quedaban ~320 px vacios en el medio) y la
     letra sube con ella, para que los renglones queden en ~100 caracteres. */
  :root { --ancho: 1080px; --lectura: 720px; --fs-base: 16px; --fs-lead: 18px; }
  @media (min-width: 1400px) {
    :root { --ancho: 1200px; --lectura: 820px; --fs-sm: 14.5px; --fs-base: 16.5px; --fs-lead: 18.5px; --fs-h3: 22.5px; --fs-h2: clamp(42px, 3.4vw, 45px); }
    .portada h1, .guia-cab h1 { max-width: 860px; }
    .portada .bajada, .guia-cab .bajada { max-width: 760px; }
    .guia-cuerpo { grid-template-columns: minmax(0, 1fr) 270px; }
  }
  @media (min-width: 1600px) {
    :root { --ancho: 1320px; --lectura: 900px; --fs-sm: 15.5px; --fs-base: 17.5px; --fs-lead: 19.5px; --fs-h3: 24px; --fs-h2: clamp(45px, 3.2vw, 48px); }
    .portada h1, .guia-cab h1 { max-width: 940px; }
    .portada .bajada, .guia-cab .bajada { max-width: 800px; }
    .buscador { max-width: 640px; }
    .guia-cuerpo { grid-template-columns: minmax(0, 1fr) 300px; }
  }
  @media (min-width: 1800px) {
    :root { --ancho: 1440px; --lectura: 980px; --fs-sm: 16.5px; --fs-base: 19px; --fs-lead: 21px; --fs-h3: 25px; --fs-h2: clamp(48px, 3vw, 52px); }
    .portada h1, .guia-cab h1 { max-width: 1000px; }
    .guia-cuerpo { grid-template-columns: minmax(0, 1fr) 330px; }
  }
  @media (min-width: 2000px) {
    :root { --ancho: 1560px; --lectura: 1080px; --fs-sm: 17.5px; --fs-base: 20.5px; --fs-lead: 22.5px; --fs-h3: 26px; --fs-h2: clamp(52px, 2.8vw, 58px); }
    .portada .bajada, .guia-cab .bajada { max-width: 880px; }
    .buscador { max-width: 700px; }
    .guia-cuerpo { grid-template-columns: minmax(0, 1fr) 360px; }
  }
  /* Monitores grandes (14/10/2026, Manu en 2560 px: "lo veo chico"): letra y columna crecen otro escalón. */
  @media (min-width: 2400px) {
    :root { --ancho: 1800px; --lectura: 1180px; --fs-meta: 14px; --fs-sm: 18.5px; --fs-base: 22px; --fs-lead: 24px; --fs-h3: 28px; --fs-h2: clamp(60px, 2.6vw, 66px); }
    .portada h1, .guia-cab h1 { max-width: 1200px; }
    .portada .bajada, .guia-cab .bajada { max-width: 960px; }
    .buscador { max-width: 780px; }
    .guia-cuerpo { grid-template-columns: minmax(0, 1fr) 420px; }
  }
  /* Guías más accionables (21/09/2026, Manu: "tiene que scrollear mucho para llegar al CTA").
     Cabecera más chica: en celular ocupaba casi toda la primera pantalla. Los minutos van en la
     línea del autor; sin las pastillas y, en celular, sin la bajada (repite el título). */
  .guia-cab .autor .min { white-space: nowrap; }
  @media (max-width: 640px) {
    .guia-cab { padding: var(--s-5) var(--s-4); margin-bottom: var(--s-5); }
    .guia-cab .migas { margin-bottom: var(--s-3); }
    .guia-cab .bajada { display: none; }
    .guia-cab h1 { margin-bottom: 0; }
    .guia-cab .autor { margin-top: var(--s-3); }
  }
  /* "Hacé esto mañana": 2 o 3 pasos concretos al cierre de un ejemplo. Caja blanca con borde,
     para no confundirse con el resumen (gris con raya azul) ni con los llamados (celeste). */
  .manana { border: 1px solid var(--borde); border-radius: var(--r-lg); padding: var(--s-4) var(--s-5); margin: var(--s-5) 0; }
  article .manana-t { display: flex; align-items: center; gap: var(--s-2); font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--marca); margin-bottom: var(--s-3); }
  .manana-t svg { width: 16px; height: 16px; flex-shrink: 0; }
  article .manana ol { list-style: none; padding: 0; margin: 0; counter-reset: paso; }
  article .manana li { counter-increment: paso; position: relative; padding-left: 36px; color: var(--tinta); margin-bottom: var(--s-2); }
  article .manana li:last-child { margin-bottom: 0; }
  .manana li::before { content: counter(paso); position: absolute; left: 0; top: 1px; width: 24px; height: 24px; border-radius: 999px; background: var(--seleccion-bg); color: var(--marca); font-size: var(--fs-meta); font-weight: 600; display: flex; align-items: center; justify-content: center; }
  /* Calculadora (CALCULADORAS): arriba de todo, apenas pasa el resumen. Campos como los de la
     descarga (borde 0.28, letra de 17 px para que el celular no haga zoom); resultado en celeste. */
  .calc { border: 1px solid var(--borde); border-radius: var(--r-lg); background: var(--w); margin-bottom: var(--s-6); overflow: hidden; scroll-margin-top: calc(76px + var(--s-4)); }
  .calc-in { padding: var(--s-5); }
  .calc .calc-t { font-size: var(--fs-h3); font-weight: 600; color: var(--navy); line-height: 1.3; margin: 0; }
  .calc-sub { font-size: var(--fs-sm); color: var(--tinta-2); margin: 4px 0 var(--s-5); }
  .calc-campos { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s-4) var(--s-5); border: 0; }
  .calc-ancho { grid-column: 1 / -1; }
  .calc-campo { min-width: 0; border: 0; }
  .calc-campo label, .calc-campo legend { display: block; font-size: var(--fs-sm); font-weight: 600; color: var(--navy); line-height: 1.35; margin-bottom: 6px; }
  .calc-opc { font-weight: 400; color: var(--tinta-3); }
  .calc-caja { display: flex; align-items: center; min-height: 48px; padding: 0 var(--s-3); border: 1px solid rgba(11,18,14,0.28); border-radius: var(--r); background: var(--w); cursor: text; }
  .calc-caja:focus-within { outline: 2px solid var(--marca); outline-offset: 1px; border-color: var(--marca); }
  .calc-caja span { color: var(--tinta-3); font-weight: 600; white-space: nowrap; }
  .calc-caja input { flex: 1; min-width: 0; height: 46px; border: 0; outline: 0; padding: 0 6px; font: inherit; font-size: 17px; color: var(--tinta); background: transparent; font-variant-numeric: tabular-nums; }
  .calc-ayuda { font-size: var(--fs-meta); color: var(--tinta-3); line-height: 1.45; margin-top: 4px; }
  .calc-seg { display: flex; gap: 4px; padding: 4px; background: var(--lienzo-2); border-radius: var(--r); }
  .calc-seg label { flex: 1; margin: 0; }
  .calc-seg input { position: absolute; opacity: 0; width: 1px; height: 1px; }
  .calc-seg span { display: flex; align-items: center; justify-content: center; min-height: 40px; padding: 0 var(--s-2); border-radius: 6px; font-size: var(--fs-sm); font-weight: 600; color: var(--tinta-2); text-align: center; line-height: 1.2; cursor: pointer; transition: background var(--t-instante); }
  .calc-seg input:checked + span { background: var(--w); color: var(--navy); box-shadow: 0 0 0 1px var(--borde); }
  .calc-seg input:focus-visible + span { outline: 2px solid var(--marca); outline-offset: 1px; }
  .calc-res { background: var(--seleccion-bg); padding: var(--s-5); }
  .calc-res p { color: var(--tinta); }
  .calc-vacio { font-size: var(--fs-sm); color: var(--tinta-2) !important; }
  .calc-error { font-size: var(--fs-sm); font-weight: 600; color: var(--riesgo) !important; }
  .calc-res-t { font-size: var(--fs-sm); color: var(--tinta-2) !important; }
  .calc-grande { font-size: clamp(30px, 7vw, 40px); font-weight: 600; line-height: 1.1; letter-spacing: -0.02em; color: var(--navy) !important; font-variant-numeric: tabular-nums; margin: 4px 0 var(--s-3); }
  .calc-grande .calc-u { font-size: var(--fs-lead); font-weight: 600; letter-spacing: 0; color: var(--tinta-2); }
  .calc-filas { list-style: none; padding: 0; margin: 0 0 var(--s-3); display: flex; flex-wrap: wrap; gap: 4px var(--s-5); }
  .calc-filas li { font-size: var(--fs-sm); color: var(--tinta-2); margin: 0; }
  .calc-filas strong { font-variant-numeric: tabular-nums; color: var(--navy); }
  .calc-piso { font-size: var(--fs-sm); }
  .calc-cta { margin-top: var(--s-4); padding-top: var(--s-4); border-top: 1px solid rgba(12,102,228,0.18); }
  .calc-cta p { font-size: var(--fs-sm); }
  .calc-cta .calc-cta-t { font-size: var(--fs-lead); font-weight: 600; line-height: 1.35; color: var(--navy); margin-bottom: 4px; }
  /* Preguntas frecuentes desplegables: una fila por pregunta, flecha a la derecha que gira al abrir */
  .faq { border-top: 1px solid var(--borde); margin-top: var(--s-3); }
  .faq details { border-bottom: 1px solid var(--borde); }
  .faq summary { display: flex; align-items: center; justify-content: space-between; gap: var(--s-4); min-height: 56px; padding: var(--s-3) 0; cursor: pointer; list-style: none; }
  .faq summary::-webkit-details-marker { display: none; }
  .faq summary h3 { margin: 0; font-size: var(--fs-base); line-height: 1.4; transition: color var(--t-instante); }
  .faq summary:hover h3 { color: var(--marca); }
  .faq summary:focus-visible { outline: 2px solid var(--marca); outline-offset: 2px; border-radius: 4px; }
  .faq .chevron { width: 20px; height: 20px; flex-shrink: 0; color: var(--tinta-3); transition: transform 200ms ease; }
  .faq details[open] .chevron { transform: rotate(180deg); color: var(--marca); }
  .faq-r { padding: 0 var(--s-6) var(--s-4) 0; }
  .faq-r p:last-child { margin-bottom: 0; }
  @media (prefers-reduced-motion: reduce) { .faq .chevron { transition: none; } }
  /* Ejemplo precargado: aviso gris arriba de los campos y chip en el resultado */
  .calc-ej { display: flex; flex-wrap: wrap; align-items: center; gap: 0 var(--s-3); margin: calc(-1 * var(--s-3)) 0 var(--s-4); padding: 4px var(--s-3); background: var(--lienzo); border-radius: var(--r); font-size: var(--fs-sm); color: var(--tinta-2); }
  .calc-ej[hidden], .calc-chip[hidden] { display: none; }
  .calc-ej strong { color: var(--tinta); }
  .calc-ej-btn { min-height: 36px; padding: 0; border: 0; background: none; font: inherit; font-weight: 600; color: var(--marca); text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
  .calc-res .calc-chip { display: inline-block; margin-bottom: var(--s-2); padding: 2px 10px; border-radius: 999px; background: var(--w); font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--marca); }
  /* Dibujos del resultado, sobre tarjeta blanca. Costo en gris, lo que queda en azul marca, pérdida en rojo. */
  .calc-viz { margin: 0 0 var(--s-4); padding: var(--s-3) var(--s-4); background: var(--w); border-radius: var(--r); }
  .calc-res .vz-titulo { font-size: var(--fs-meta); font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--tinta-3); margin-bottom: var(--s-2); }
  .vz-barra { display: flex; height: 14px; border-radius: 999px; overflow: hidden; background: var(--lienzo-2); }
  .vz-barra i { display: block; height: 100%; }
  .c-costo { background: var(--secondary-dark); }
  .c-queda { background: var(--marca); }
  .c-base { background: var(--navy); }
  .c-suma { background: #7DB1F4; }
  .c-neg { background: var(--riesgo); }
  .vz-refpista { position: relative; height: 6px; margin-top: 3px; }
  .vz-ref { position: absolute; top: 0; height: 4px; border-radius: 2px; background: var(--navy); }
  .calc-res ul.vz-ley { list-style: none; padding: 0; margin: var(--s-2) 0 0; display: flex; flex-wrap: wrap; gap: 2px var(--s-4); }
  .calc-res .vz-ley li { display: flex; align-items: center; gap: 6px; margin: 0; font-size: var(--fs-sm); color: var(--tinta-2); }
  .vz-ley li i { width: 10px; height: 10px; border-radius: 3px; flex-shrink: 0; }
  .vz-ley li i.vz-guion { height: 0; border-radius: 0; border-top: 2px dashed var(--tinta-3); }
  .vz-ley strong { color: var(--navy); font-variant-numeric: tabular-nums; }
  .calc-res .vz-nota { font-size: var(--fs-meta); color: var(--tinta-3); margin-top: 4px; }
  .vz-cas { display: grid; gap: var(--s-2); }
  .vz-f { display: grid; grid-template-columns: minmax(0, 1fr) auto; column-gap: var(--s-3); row-gap: 3px; align-items: baseline; }
  .vz-t { font-size: var(--fs-sm); color: var(--tinta-2); line-height: 1.3; }
  .vz-n { font-size: var(--fs-sm); font-weight: 600; color: var(--navy); font-variant-numeric: tabular-nums; white-space: nowrap; }
  .vz-pista { grid-column: 1 / -1; position: relative; height: 10px; border-radius: 3px; background: var(--lienzo-2); }
  .vz-pista i { position: absolute; top: 0; bottom: 0; border-radius: 3px; }
  .vz-cero { position: absolute; top: -3px; bottom: -3px; width: 2px; margin-left: -1px; background: var(--tinta-2); }
  .vz-tot { padding-top: var(--s-2); border-top: 1px solid var(--borde); }
  .vz-tot .vz-t { font-weight: 600; color: var(--navy); }
  .vz-rojo .vz-n, .vz-rojo .vz-t { color: var(--riesgo); }
  .vz-pe { display: block; width: 100%; height: auto; font-family: 'Inter', system-ui, sans-serif; overflow: visible; }
  .vz-pe line { fill: none; }
  .vz-pe .l-eje { stroke: var(--tinta-3); stroke-width: 1; }
  .vz-pe .l-fijos { stroke: var(--tinta-3); stroke-width: 1.5; stroke-dasharray: 4 4; }
  .vz-pe .l-cost { stroke: var(--navy); stroke-width: 2.5; }
  .vz-pe .l-ing { stroke: var(--marca); stroke-width: 2.5; }
  .vz-pe .l-guia { stroke: var(--marca); stroke-width: 1; stroke-dasharray: 2 3; }
  .vz-pe .p-pe { fill: var(--marca); stroke: var(--w); stroke-width: 2; }
  .vz-pe text { font-size: 11px; fill: var(--tinta-2); }
  .vz-pe .t-pe { font-size: 12px; font-weight: 600; fill: var(--navy); }
  .vz-pe .t-ing { font-weight: 600; fill: var(--marca); }
  .vz-pe .t-cost { font-weight: 600; fill: var(--navy); }
  .calc-cta .btn { margin-top: var(--s-3); }
  /* Desde tablet, campos a la izquierda y resultado a la derecha (21/09/2026, Manu no encontraba
     el resultado): el número cambia a la vista mientras se escribe. */
  @media (min-width: 768px) {
    .calc { display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr); }
    .calc-res { display: flex; flex-direction: column; }
    .calc-cta { margin-top: auto; }
    .calc-grande { font-size: 36px; }
    .calc-filas { flex-direction: column; }
  }
  @media (max-width: 640px) {
    .calc-in, .calc-res { padding: var(--s-4); }
    .calc-campos { column-gap: var(--s-3); }
    .calc-caja { padding: 0 var(--s-2); }
  }
  /* Barra fija abajo en celular y tablet: aparece al pasar la cabecera y se esconde cuando ya
     se ve otro llamado al diagnóstico. Mientras está, el botón de la barra de arriba se apaga
     para que no haya dos botones iguales en pantalla. */
  .barra-dx { display: none; }
  @media (max-width: 900px) {
    .barra-dx { display: flex; position: fixed; left: 0; right: 0; bottom: 0; z-index: 90; align-items: center; justify-content: space-between; gap: var(--s-3); padding: var(--s-3) var(--s-4) calc(var(--s-3) + env(safe-area-inset-bottom)); background: var(--navy); border-top: 1px solid var(--w-18); transform: translateY(110%); transition: transform 200ms ease; }
    .barra-dx.on { transform: none; }
    .barra-dx p { display: flex; flex-direction: column; min-width: 0; line-height: 1.3; }
    .barra-dx strong { color: var(--w); font-size: var(--fs-sm); }
    .barra-dx span { color: var(--secondary-dark); font-size: var(--fs-meta); }
    .barra-dx .btn { margin: 0; flex-shrink: 0; white-space: nowrap; }
    body:has(.barra-dx) footer { padding-bottom: calc(var(--s-6) + 76px); }
    .head-cta { transition: opacity var(--t-instante); }
    body.barra-visible .head-cta { opacity: 0; pointer-events: none; }
  }
  @media (prefers-reduced-motion: reduce) { .barra-dx { transition: none; } }
"""


# Íconos por tema (los de los pilares de la home), en azul marca sobre caja --seleccion-bg.
ICONOS = {
    'Costos y precios': '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/>',
    'Resultado económico': '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    'Flujo de caja': '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>',
    'Indicadores de gestión': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
}
CHEVRON = ('<svg class="chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg>')
CIRCULOS = ('<svg class="circulos" viewBox="0 0 200 200" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
            '<circle cx="100" cy="100" r="96"/><circle cx="100" cy="100" r="66"/><circle cx="100" cy="100" r="36"/></svg>')

# Índice ordenado por el problema que resuelve cada guía, en la voz del dueño (14/09/2026).
# 'corto' va en el eyebrow de la guía y de su imagen; 'atajo' en las pastillas de la portada.
# 'pendientes': guías futuras; aparecen solas cuando exista tools/guias/<slug>.html.
PROBLEMAS = [
    {'id': 'no-se-cuanto-me-cuesta', 'titulo': 'No sé cuánto me cuesta lo que vendo', 'atajo': 'No sé cuánto me cuesta',
     'corto': 'Costos', 'linea': 'Calculá el costo real de cada plato y de todo lo que vendés.',
     'slugs': ['costo-de-un-plato', 'merma', 'planilla-de-costos', 'food-cost', 'costos-fijos-y-variables',
               'costos-de-un-restaurante', 'costos-de-una-panaderia', 'costos-de-una-cafeteria']},
    {'id': 'no-se-que-precio-poner', 'titulo': 'No sé qué precio poner', 'atajo': 'No sé qué precio poner',
     'corto': 'Precios', 'linea': 'Poné precios que cubran todos tus costos y te dejen ganancia.',
     'slugs': ['precio-de-venta', 'margen-de-ganancia', 'actualizar-precios-por-inflacion']},
    {'id': 'vendo-bien-pero-no-me-queda-plata', 'titulo': 'Vendo bien pero no me queda plata', 'atajo': 'No me queda plata',
     'corto': 'Ganancia', 'linea': 'Mirá cuánto ganó de verdad el negocio y cuánto tenés que vender para no perder.',
     'slugs': ['estado-de-resultados', 'punto-de-equilibrio', 'rentabilidad-de-un-negocio', 'formulas-financieras']},
    {'id': 'nunca-llego-con-la-plata', 'titulo': 'Nunca llego con la plata para pagar', 'atajo': 'No llego a pagar',
     'corto': 'Caja', 'linea': 'Sabé cuánta plata necesitás para pagar todo a tiempo mientras esperás cobrar.',
     'slugs': ['flujo-de-caja', 'capital-de-trabajo']},
]


def svg_icono(eje):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{ICONOS[eje]}</svg>')


def grupos_con(guias):
    """Cada guía en exactamente un problema; devuelve [(problema, [guías])] y el problema de cada slug."""
    por_slug = {g['slug']: g for g in guias}
    todos = [s for p in PROBLEMAS for s in p['slugs']]
    repetidas = sorted({s for s in todos if todos.count(s) > 1})
    assert not repetidas, f'Guías en más de un problema: {repetidas}'
    faltan = [s for s in todos if s not in por_slug]
    assert not faltan, f'Slugs del índice sin guía: {faltan}'
    pendientes = [s for p in PROBLEMAS for s in p.get('pendientes', [])]
    huerfanas = [g['slug'] for g in guias if g['slug'] not in todos and g['slug'] not in pendientes]
    assert not huerfanas, f'Guías sin problema en el índice: {huerfanas}'
    grupos, de = [], {}
    for p in PROBLEMAS:
        lista = [por_slug[s] for s in p['slugs'] + p.get('pendientes', []) if s in por_slug]
        for g in lista:
            de[g['slug']] = p
        grupos.append((p, lista))
    return grupos, de


# Fórmulas como en un libro (16/09/2026, pedido de Manu): siglas, fracción con raya y referencias
# abajo que dicen qué es cada sigla y en qué se mide (unidades, pesos, %). En la fuente se escribe:
#   <formula>
#   > Título opcional de la fórmula que sigue
#   PE = CF / (P − CVu)
#   PE: Punto de equilibrio | unidades que tenés que vender por mes
#   CF: Costos fijos | pesos por mes
#   </formula>
# Las líneas con "=" son ecuaciones; "/" o "÷" arman la fracción. Las líneas "SIGLA: texto | unidad" son referencias.
_OPS = {'+': '+', '−': '−', '-': '−', '×': '×', '=': '='}


def _tokens(s):
    out, buf = [], ''
    for ch in s:
        if ch in '()/÷' or ch in _OPS:
            if buf.strip():
                out.append(buf.strip())
            buf = ''
            out.append('/' if ch == '÷' else ch)
        else:
            buf += ch
    if buf.strip():
        out.append(buf.strip())
    return out


def _expr(tk, i):
    nodos = []
    nodo, i = _termino(tk, i)
    nodos.append(nodo)
    while i < len(tk) and tk[i] in _OPS:
        op = _OPS[tk[i]]
        nodo, i = _termino(tk, i + 1)
        nodos += [('op', op), nodo]
    return ('seq', nodos), i


def _termino(tk, i):
    nodo, i = _factor(tk, i)
    while i < len(tk) and tk[i] == '/':
        den, i = _factor(tk, i + 1)
        nodo = ('frac', nodo, den)
    return nodo, i


def _factor(tk, i):
    if tk[i] == '(':
        dentro, i = _expr(tk, i + 1)
        assert i < len(tk) and tk[i] == ')', 'Fórmula con paréntesis sin cerrar'
        return ('grupo', dentro), i + 1
    if tk[i] in ('−', '-'):
        # Signo negativo de un resultado (−$3.200.000, −18 días): va pegado al número.
        nodo, i = _factor(tk, i + 1)
        if nodo[0] == 'atomo':
            return ('atomo', '−' + nodo[1]), i
        return ('seq', [('op', '−'), nodo]), i
    return ('atomo', tk[i]), i + 1


def _html_nodo(n, suelto=False):
    tipo = n[0]
    if tipo == 'atomo':
        t = n[1]
        # Siglas cortas (CF, CMV) en cursiva, como en un libro; nombres con palabras en letra normal.
        if not re.search(r'[A-Za-zÁÉÍÓÚáéíóúñÑ]', t):
            clase = 'ec-n'
        elif ' ' in t or len(t) > 5:
            clase = 'ec-w'
        else:
            clase = 'ec-v'
        return f'<span class="{clase}">{html.escape(t)}</span>'
    if tipo == 'op':
        return f'<span class="ec-op">{n[1]}</span>'
    if tipo == 'seq':
        # El "=" viaja pegado a lo que sigue: si la línea no entra, no queda colgado al final del renglón.
        partes, xs = [], n[1]
        for k, x in enumerate(xs):
            if k and xs[k - 1] == ('op', '='):
                partes[-1] = f'<span class="ec-g">{partes[-1]}{_html_nodo(x)}</span>'
            else:
                partes.append(_html_nodo(x))
        return ''.join(partes)
    if tipo == 'grupo':
        # Numerador y denominador no llevan paréntesis: la raya ya agrupa.
        return _html_nodo(n[1]) if suelto else f'<span class="ec-p">(</span>{_html_nodo(n[1])}<span class="ec-p">)</span>'
    if tipo == 'frac':
        return (f'<span class="ec-frac"><span class="ec-num">{_html_nodo(n[1], True)}</span>'
                f'<span class="ec-sr"> dividido por </span><span class="ec-den">{_html_nodo(n[2], True)}</span></span>')
    raise ValueError(tipo)


def formula_html(fuente):
    lineas, refs = [], []
    for linea in [x.strip() for x in fuente.strip().splitlines() if x.strip()]:
        if linea.startswith('>'):
            lineas.append(f'<p class="ec-t">{html.escape(linea[1:].strip())}</p>')
        elif '=' in linea:
            tk = _tokens(linea)
            arbol, fin = _expr(tk, 0)
            assert fin == len(tk), f'No pude leer la fórmula: {linea}'
            lineas.append(f'<div class="ec-linea">{_html_nodo(arbol)}</div>')
        else:
            m = re.match(r'([^:]+):\s*(.+)', linea)
            assert m, f'Línea de fórmula sin "=" ni "SIGLA: texto": {linea}'
            texto, _, unidad = m.group(2).partition('|')
            u = f' <span class="ec-u">{html.escape(unidad.strip())}</span>' if unidad.strip() else ''
            refs.append(f'<div><dt>{html.escape(m.group(1).strip())}</dt><dd>{html.escape(texto.strip())}{u}</dd></div>')
    dl = f'<dl class="ec-ref">{"".join(refs)}</dl>' if refs else ''
    return f'<figure class="ecuacion">{"".join(lineas)}{dl}</figure>'


def con_formulas(cuerpo):
    return re.sub(r'<formula>(.*?)</formula>', lambda m: formula_html(m.group(1)), cuerpo, flags=re.S)


# "Hacé esto mañana" (21/09/2026): pasos concretos al cierre de un ejemplo. En la fuente:
#   <manana>
#   Primer paso (puede llevar <strong> o <a>)
#   Segundo paso
#   </manana>
# Cada línea es un paso. Máximo 3: si hacen falta más, la guía está pidiendo demasiado para mañana.
MANANA_ICONO = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
                'stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>')


def manana_html(fuente):
    pasos = [x.strip() for x in fuente.strip().splitlines() if x.strip()]
    assert 1 <= len(pasos) <= 3, f'"Hacé esto mañana" con {len(pasos)} pasos: van de 1 a 3'
    return (f'<aside class="manana"><p class="manana-t">{MANANA_ICONO}Hacé esto mañana</p>'
            f'<ol>{"".join(f"<li>{p}</li>" for p in pasos)}</ol></aside>')


def con_manana(cuerpo):
    return re.sub(r'<manana>(.*?)</manana>', lambda m: manana_html(m.group(1)), cuerpo, flags=re.S)


# Calculadoras dentro de la guía (21/09/2026, Manu: "tiene que estar accionable antes"). Una guía la
# activa con "calculadora": "<clave>" en su META y va justo después del resumen, en la segunda pantalla
# del celular, con su botón al diagnóstico (origen guia-<slug>-calculadora). Cada calculadora es una
# receta: los campos y la cuenta, que es la misma fórmula que explica la guía. El motor (CALC_JS) es
# uno solo: formatea los pesos, muestra el resultado y mide el uso.
#   campo: id, label, tipo (pesos | pct | num), ayuda (puede llevar <a>), ph, valor, sufijo,
#          opc (opcional), ancho (False = media columna), req (dispara la bajada en celular)
#   calculo: función JS (v, ri, h) -> {estado: 'vacio' | 'error' | 'lleno', error, t, grande, unidad, filas, piso}
#            v = valores (NaN si está vacío); ri = responsable inscripto; h = ayudantes de formato.
CTA_CALC = ('¿No estás seguro de alguno de estos números? El diagnóstico te muestra en 3 minutos '
            'cuáles tenés claros y cuáles no. Son 12 preguntas, gratis.')
SUB_CALC = 'Con los números de tu último mes. Tus números no se guardan ni se envían.'

CALCULADORAS = {
    'punto-de-equilibrio': {
        'titulo': 'Calculá tu punto de equilibrio',
        'campos': [
            {'id': 'fijos', 'label': 'Gastos fijos del mes', 'tipo': 'pesos', 'ph': '6.000.000', 'req': True,
             'ayuda': 'Alquiler, sueldos con aguinaldo, servicios, contador, intereses de préstamos y tu propio sueldo.'},
            {'id': 'var', 'label': 'De cada $100 que vendés, ¿cuánto se te va en mercadería y envases?', 'tipo': 'pct',
             'pre': '$', 'sufijo': 'de cada $100', 'ph': '35', 'req': True,
             'ayuda': 'Si no lo sabés, en la guía de <a href="/guias/food-cost">food cost</a> ves cómo sacarlo.'},
            {'id': 'dias', 'label': 'Días que abrís por mes', 'tipo': 'num', 'valor': '26', 'sufijo': 'días', 'ancho': False},
            {'id': 'ticket', 'label': 'Gasto por cliente', 'tipo': 'pesos', 'ph': '20.000', 'opc': True, 'ancho': False,
             'ayuda': 'En promedio, lo que ves en la caja.'},
        ],
        'iva': 'Poné los gastos sin IVA. El resultado ya te lo da con IVA, como lo ves en la caja.',
        'vacio': 'Completá tus gastos fijos y cuánto se te va en mercadería y acá aparece cuánto tenés que vender.',
        'calculo': """function (v, ri, h) {
      if (!(v.fijos > 0) || isNaN(v.var)) return { estado: 'vacio' };
      if (v.var >= 100) return { estado: 'error', error: 'Si la mercadería se lleva $100 o más de cada $100 que vendés, no hay venta que alcance: cada venta te hace perder. Primero revisá tus precios.' };
      if (!(v.dias >= 1 && v.dias <= 31)) return { estado: 'error', error: 'Poné cuántos días abrís por mes: un número entre 1 y 31.' };
      // Punto de equilibrio en pesos = costos fijos / margen de contribución %. Con IVA si es responsable inscripto.
      var mes = v.fijos / (1 - v.var / 100) * (ri ? 1.21 : 1), dia = mes / v.dias;
      var filas = [h.B(h.P(mes)) + ' por mes'];
      if (v.ticket > 0) filas.push('unos ' + h.B(h.N(Math.ceil(dia / v.ticket))) + ' clientes por día');
      return { estado: 'lleno', t: 'Para no perder plata tenés que vender', grande: h.P(dia), unidad: 'por día', filas: filas,
               viz: { tipo: 'pe', F: v.fijos, cv: v.var / 100, etiqueta: h.P(mes) + ' por mes' },
               cta: { t: '¿Hoy vendés ' + h.P(dia) + ' por día?', p: 'Si no estás seguro, el problema suele estar en los costos o en los precios. El diagnóstico te muestra cuál de los dos es.', tag: 'pe' },
               piso: 'Es el piso, no la meta: vendiendo eso no ganás nada. Tu ganancia y los impuestos, como Ingresos Brutos, van arriba de este número.' };
    }""",
    },
    'costo-ingrediente': {
        'titulo': 'Calculá cuánto te cuesta un ingrediente en el plato',
        'sub': 'Con el precio que pagás hoy. Tus números no se guardan ni se envían.',
        'campos': [
            {'id': 'kilo', 'label': 'Precio por kilo del ingrediente', 'tipo': 'pesos', 'ph': '12.000', 'req': True,
             'ayuda': 'Lo que pagás hoy. Sin IVA si sos responsable inscripto.'},
            {'id': 'rinde', 'label': 'De cada kilo que comprás, ¿cuánto te queda limpio para usar?', 'tipo': 'pct',
             'sufijo': '%', 'ph': '80', 'req': True,
             'ayuda': 'Si de 1 kilo de nalga te quedan 800 g limpios, poné 80.'},
            {'id': 'gramos', 'label': 'Gramos limpios en el plato', 'tipo': 'num', 'ph': '200', 'sufijo': 'g', 'req': True},
        ],
        'vacio': 'Completá el precio, cuánto te queda limpio y los gramos, y acá aparece lo que te cuesta ese ingrediente en cada plato.',
        'calculo': """function (v, ri, h) {
      if (!(v.kilo > 0) || !(v.rinde > 0) || !(v.gramos > 0)) return { estado: 'vacio' };
      if (v.rinde > 100) return { estado: 'error', error: 'No te puede quedar más de lo que compraste: poné 100 o menos.' };
      // Costo real por kilo = precio por kilo / rendimiento; costo = costo real por kilo / 1.000 × gramos
      var real = v.kilo / (v.rinde / 100), costo = real / 1000 * v.gramos, compra = v.gramos / (v.rinde / 100);
      return { estado: 'lleno', t: 'Ese ingrediente te cuesta', grande: h.P(costo), unidad: 'por plato',
               viz: { tipo: 'barra', titulo: 'De cada kilo que comprás', u: 'g', partes: [{ t: 'Lo que usás', v: v.rinde, c: 'queda' }, { t: 'Lo que se pierde al limpiar', v: 100 - v.rinde, c: 'costo' }] },
               cta: { t: '¿Tenés el costo de todos tus platos al día?', p: 'Con la inflación, un plato que ayer dejaba plata hoy puede hacerte perder. El diagnóstico te muestra si tus costos y tus precios están al día.', tag: 'costo' },
               filas: [h.B(h.P(real)) + ' el kilo limpio', 'Tenés que comprar ' + h.B(h.N(Math.round(compra)) + ' g') + ' por plato'],
               piso: 'Hacé la misma cuenta con cada ingrediente del plato y sumalos: ese es el costo del plato.' };
    }""",
    },
    'food-cost': {
        'titulo': 'Calculá el food cost de un plato',
        'sub': 'Con lo que te cuesta hoy. Tus números no se guardan ni se envían.',
        'campos': [
            {'id': 'costo', 'label': '¿Cuánto te cuesta hacer el plato?', 'tipo': 'pesos', 'ph': '4.200', 'req': True,
             'ayuda': 'Si no lo sabés, sacalo con la guía de <a href="/guias/costo-de-un-plato">costo de un plato</a>.'},
            {'id': 'precio', 'label': 'Precio de carta', 'tipo': 'pesos', 'ph': '16.800', 'req': True,
             'ayuda': 'Lo que cobrás por el plato.'},
        ],
        'iva': 'Poné el costo sin IVA y el precio de carta con IVA, como lo cobrás.',
        'vacio': 'Completá el costo y el precio del plato y acá aparece su food cost.',
        'calculo': """function (v, ri, h) {
      if (!(v.costo > 0) || !(v.precio > 0)) return { estado: 'vacio' };
      // Food cost del plato % = costo del plato / precio sin IVA × 100
      var sin = ri ? v.precio / 1.21 : v.precio, fc = v.costo / sin * 100;
      if (fc >= 100) return { estado: 'error', error: 'El plato te cuesta lo mismo o más de lo que cobrás por él: perdés plata en cada uno. Revisá el precio o la receta.' };
      var filas = ['Te quedan ' + h.B(h.P(sin - v.costo)) + ' de cada plato para pagar sueldos, alquiler y el resto'];
      if (ri) filas.push('Precio sin IVA: ' + h.B(h.P(sin)));
      var cta = fc > 35
        ? { t: 'Ese plato se lleva ' + h.pct(fc) + ' en mercadería: está arriba de lo habitual.', p: 'Casi siempre son aumentos de proveedores que no pasaste al precio. El diagnóstico te muestra si pasa lo mismo en el resto del negocio.', tag: 'fc-alto' }
        : { t: 'Ese plato está en ' + h.pct(fc) + '. ¿Y el resto de la carta?', p: 'Que un plato esté bien no quiere decir que el negocio gane. El diagnóstico revisa los cuatro eslabones de tu negocio.', tag: 'fc-ok' };
      return { estado: 'lleno', t: 'El food cost de ese plato es', grande: h.pct(fc), filas: filas, cta: cta,
               viz: { tipo: 'barra', titulo: 'De cada $100 que cobrás por el plato, sin IVA', ref: [25, 35], partes: [{ t: 'Mercadería', v: fc, c: 'costo' }, { t: 'Te queda', v: 100 - fc, c: 'queda' }] },
               piso: 'Más que la referencia, te sirve fijar tu objetivo y mirar cómo se mueve mes a mes.' };
    }""",
    },
    'precio': {
        'titulo': 'Calculá el precio de un plato o un producto',
        'sub': 'Con lo que te cuesta hoy. Tus números no se guardan ni se envían.',
        'campos': [
            {'id': 'costo', 'label': '¿Cuánto te cuesta el plato o el producto?', 'tipo': 'pesos', 'ph': '4.200', 'req': True,
             'ayuda': 'Si no lo sabés, sacalo con la guía de <a href="/guias/costo-de-un-plato">costo de un plato</a>.'},
            {'id': 'fc', 'label': 'De cada $100 que cobrás, ¿cuánto querés que sea costo?', 'tipo': 'pct',
             'pre': '$', 'sufijo': 'de cada $100', 'ph': '30', 'req': True,
             'ayuda': 'En gastronomía se toma como referencia entre $25 y $35 de cada $100.'},
        ],
        'iva': 'Poné el costo sin IVA. El precio de carta te lo damos con IVA.',
        'vacio': 'Completá el costo y cuánto querés que sea costo de cada $100, y acá aparece el precio.',
        'calculo': """function (v, ri, h) {
      if (!(v.costo > 0) || isNaN(v.fc)) return { estado: 'vacio' };
      if (!(v.fc > 0 && v.fc < 100)) return { estado: 'error', error: 'Poné un número mayor que 0 y menor que 100.' };
      // Precio sin IVA = costo / food cost que querés; precio de carta = precio sin IVA × 1,21
      var sin = v.costo / (v.fc / 100), carta = ri ? sin * 1.21 : sin;
      var filas = ['Te deja ' + h.B(h.P(sin - v.costo)) + ' por venta para pagar los gastos fijos'];
      if (ri) filas.push('Sin IVA: ' + h.B(h.P(sin)));
      return { estado: 'lleno', t: 'Con ese costo, el precio de carta es', grande: h.P(carta), filas: filas,
               viz: { tipo: 'barra', titulo: 'De cada $100 del precio, sin IVA', ref: [25, 35], partes: [{ t: 'Costo', v: v.fc, c: 'costo' }, { t: 'Te deja', v: 100 - v.fc, c: 'queda' }] },
               cta: { t: '¿Hoy cobrás ' + h.P(carta) + ' o menos?', p: 'Si cobrás menos, cada venta te deja menos de lo que pensás. El diagnóstico te muestra si tus precios cubren tus costos.', tag: 'precio' },
               piso: 'Es el punto de partida, no el precio final: comparalo con lo que cobra tu competencia y con cómo querés que te vean.' };
    }""",
    },
    'actualizar': {
        'titulo': 'Calculá cuánto subir un precio',
        'sub': 'Con lo que te cuesta hoy. Tus números no se guardan ni se envían.',
        'campos': [
            {'id': 'c0', 'label': '¿Cuánto te costaba antes del aumento?', 'tipo': 'pesos', 'ph': '4.145', 'req': True,
             'ayuda': 'El costo del plato o el producto, de tu <a href="/guias/costo-de-un-plato">ficha de costo</a>.'},
            {'id': 'c1', 'label': '¿Cuánto te cuesta hoy?', 'tipo': 'pesos', 'ph': '4.445', 'req': True,
             'ayuda': 'Con los precios nuevos de tus proveedores: lo que te sale volver a comprarlo hoy.'},
            {'id': 'precio', 'label': '¿A cuánto lo vendés hoy?', 'tipo': 'pesos', 'ph': '16.800', 'req': True,
             'ayuda': 'El precio que cobrás, como lo ve el cliente.'},
        ],
        'iva': 'Poné los costos sin IVA y el precio con IVA, como lo cobrás.',
        'vacio': 'Completá los dos costos y tu precio de hoy, y acá aparece el precio nuevo.',
        'calculo': """function (v, ri, h) {
      if (!(v.c0 > 0) || !(v.c1 > 0) || !(v.precio > 0)) return { estado: 'vacio' };
      var sin = ri ? v.precio / 1.21 : v.precio;
      if (v.c0 >= sin) return { estado: 'error', error: 'Con ese precio ya perdías plata antes del aumento: el costo es igual o mayor que lo que cobrás sin IVA. Revisá los números.' };
      // Precio nuevo = precio actual × costo de hoy / costo anterior, redondeado para arriba a los $100
      var nuevo = Math.ceil(v.precio * v.c1 / v.c0 / 100) * 100, sinN = ri ? nuevo / 1.21 : nuevo;
      var fcN = v.c1 / sinN * 100;
      var filas = [(nuevo >= v.precio ? 'Subís ' : 'Bajás ') + h.B(h.pct(Math.abs(nuevo / v.precio - 1) * 100)) + ' (redondeado para arriba a los $100)'];
      if (v.c1 > v.c0) {
        filas.push('Si no subís, cada venta te deja ' + h.B(h.P(v.c1 - v.c0)) + ' menos');
        filas.push('Y el costo pasa a ser el ' + h.B(h.pct(v.c1 / sin * 100)) + ' del precio sin IVA, en vez del ' + h.pct(v.c0 / sin * 100));
      }
      return { estado: 'lleno', t: 'Para que te siga dejando lo mismo de cada $100, cobrá', grande: h.P(nuevo), filas: filas,
               viz: { tipo: 'barra', titulo: 'De cada $100 del precio nuevo, sin IVA', ref: [25, 35], partes: [{ t: 'Costo', v: fcN, c: 'costo' }, { t: 'Te deja', v: 100 - fcN, c: 'queda' }] },
               cta: { t: '¿Y el resto de tu carta está al día?', p: 'Si un precio estaba atrasado, seguro hay más. El diagnóstico te muestra si tus precios cubren tus costos.', tag: 'actualizar' },
               piso: 'Es tu piso con los costos de hoy: comparalo con lo que cobra tu competencia antes de cambiar la carta.' };
    }""",
    },
    'margen': {
        'titulo': 'Calculá el margen de un producto',
        'sub': 'Con lo que te cuesta hoy. Tus números no se guardan ni se envían.',
        'campos': [
            {'id': 'precio', 'label': '¿A cuánto lo vendés?', 'tipo': 'pesos', 'ph': '17.500', 'req': True,
             'ayuda': 'El precio que cobrás.'},
            {'id': 'costo', 'label': '¿Cuánto te cuesta?', 'tipo': 'pesos', 'ph': '10.500', 'req': True,
             'ayuda': 'Lo que te sale volver a comprarlo o hacerlo hoy, no lo que pagaste hace dos meses.'},
        ],
        'iva': 'Poné el costo sin IVA y el precio con IVA, como lo cobrás.',
        'vacio': 'Completá el precio y el costo y acá aparece tu margen.',
        'calculo': """function (v, ri, h) {
      if (!(v.precio > 0) || !(v.costo > 0)) return { estado: 'vacio' };
      // Margen % = (precio sin IVA − costo) / precio sin IVA × 100; markup % = (precio sin IVA − costo) / costo × 100
      var sin = ri ? v.precio / 1.21 : v.precio, gan = sin - v.costo;
      if (gan <= 0) return { estado: 'error', error: 'Lo vendés a lo mismo o a menos de lo que te cuesta: en cada venta perdés ' + h.P(-gan) + '. Revisá el precio.' };
      return { estado: 'lleno', t: 'Tu margen es', grande: h.pct(gan / sin * 100),
               viz: { tipo: 'barra', titulo: 'De cada $100 que cobrás, sin IVA', partes: [{ t: 'Costo', v: v.costo / sin * 100, c: 'costo' }, { t: 'Te queda', v: gan / sin * 100, c: 'queda' }] },
               cta: { t: 'Te quedan ' + h.P(gan) + ' por venta. ¿Te alcanza para pagar el mes?', p: 'El margen de un producto no te dice si el negocio gana. El diagnóstico te muestra por dónde se te escapa la plata.', tag: 'margen' },
               filas: ['Te quedan ' + h.B(h.P(gan)) + ' por venta', 'Markup: ' + h.B(h.pct(gan / v.costo * 100)) + ' (lo que le sumás al costo)'],
               piso: 'Hacé esta cuenta con los 10 productos que más vendés.' };
    }""",
    },
    'eerr': {
        'titulo': 'Calculá cuánto te dejó el mes',
        'campos': [
            {'id': 'ventas', 'label': 'Lo que vendiste el mes pasado', 'tipo': 'pesos', 'ph': '30.000.000', 'req': True,
             'ayuda': 'Sin IVA si sos responsable inscripto.'},
            {'id': 'com', 'label': 'Comisiones de tarjetas y apps', 'tipo': 'pesos', 'ph': '1.200.000', 'opc': True},
            {'id': 'cmv', 'label': 'Mercadería que usaste', 'tipo': 'pesos', 'ph': '9.700.000', 'req': True,
             'ayuda': 'Si no lo sabés, en la guía de <a href="/guias/food-cost">CMV</a> ves cómo sacarlo.'},
            {'id': 'gastos', 'label': 'Sueldos, alquiler, servicios y demás gastos del mes', 'tipo': 'pesos', 'ph': '14.650.000', 'req': True,
             'ayuda': 'Con tu propio sueldo, si trabajás en el negocio.'},
        ],
        'vacio': 'Completá las ventas, la mercadería y los gastos del mes y acá aparece cuánto te dejó.',
        'calculo': """function (v, ri, h) {
      if (!(v.ventas > 0) || isNaN(v.cmv) || isNaN(v.gastos)) return { estado: 'vacio' };
      // Ventas netas = ventas − comisiones; utilidad bruta = netas − CMV; resultado operativo = bruta − estructura
      var netas = v.ventas - (v.com || 0);
      if (!(netas > 0)) return { estado: 'error', error: 'Las comisiones no pueden ser más que lo que vendiste: revisá los números.' };
      var bruta = netas - v.cmv, res = bruta - v.gastos, cada = h.d1(Math.abs(res) / netas * 100);
      var filas = [(res >= 0 ? 'De cada $100 que vendiste te quedaron ' : 'De cada $100 que vendiste perdiste ') + h.B('$' + cada)];
      var cta = res < 0
        ? { t: '¿Sabés por dónde se te fue?', p: 'El diagnóstico te muestra dónde está la pérdida: en los costos, en los precios, en la caja o en cómo se decide.', tag: 'eerr-perdida' }
        : { t: 'El mes te dejó ' + h.P(res) + '. ¿Es lo que esperabas?', p: 'Si sentís que vendés bien pero no te queda plata, el diagnóstico te muestra por dónde se escapa.', tag: 'eerr-ganancia' };
      var pasos = [{ t: 'Vendiste', v: v.ventas, tipo: 'base' }];
      if (v.com > 0) pasos.push({ t: 'Comisiones', v: -v.com });
      pasos.push({ t: 'Mercadería', v: -v.cmv }, { t: 'Sueldos, alquiler y gastos', v: -v.gastos }, { t: res >= 0 ? 'Te quedó' : 'Perdiste', tipo: 'total' });
      return { estado: 'lleno', t: res >= 0 ? 'El mes te dejó' : 'El mes te hizo perder', grande: h.P(Math.abs(res)), filas: filas, cta: cta,
               viz: { tipo: 'cascada', pasos: pasos },
               piso: 'Todavía faltan los intereses de préstamos y los impuestos, como Ingresos Brutos.' };
    }""",
    },
    'rentabilidad': {
        'titulo': 'Calculá la rentabilidad de tu negocio',
        'campos': [
            {'id': 'ventas', 'label': 'Lo que vendiste en el mes', 'tipo': 'pesos', 'ph': '30.000.000', 'req': True,
             'ayuda': 'Sin IVA si sos responsable inscripto.'},
            {'id': 'res', 'label': 'Lo que te quedó en el mes', 'tipo': 'pesos', 'ph': '4.547.500', 'req': True,
             'ayuda': 'Ventas menos todos los gastos, con tu sueldo incluido. Si no lo tenés, sacalo con el <a href="/guias/estado-de-resultados">estado de resultados</a>.'},
            {'id': 'inv', 'label': 'Plata que pusiste en el negocio', 'tipo': 'pesos', 'ph': '120.000.000', 'opc': True,
             'ayuda': 'Local, equipamiento y reformas, a valores de hoy.'},
        ],
        'vacio': 'Completá lo que vendiste y lo que te quedó en el mes y acá aparece tu rentabilidad.',
        'calculo': """function (v, ri, h) {
      if (!(v.ventas > 0) || isNaN(v.res)) return { estado: 'vacio' };
      // Rentabilidad sobre ventas % = resultado neto / ventas netas × 100
      var rs = v.res / v.ventas * 100, filas = ['De cada $100 que vendés te quedan ' + h.B('$' + h.d1(rs))];
      if (v.inv > 0 && v.res > 0) {
        filas.push('Sobre lo que invertiste: ' + h.B(h.pct(v.res * 12 / v.inv * 100)) + ' por año');
        filas.push('Recuperás la inversión en unos ' + h.B(h.N(Math.round(v.inv / v.res))) + ' meses');
      }
      return { estado: 'lleno', t: 'Tu rentabilidad sobre ventas es', grande: h.pct(rs), filas: filas,
               viz: rs > 0 && rs < 100 ? { tipo: 'barra', titulo: 'De cada $100 que vendés', partes: [{ t: 'Gastos', v: 100 - rs, c: 'costo' }, { t: 'Te queda', v: rs, c: 'queda' }] } : null,
               cta: { t: 'De cada $100 que vendés te quedan $' + h.d1(rs) + '. ¿Te alcanza?', p: 'El diagnóstico te muestra cuál de los cuatro eslabones de tu negocio es el que más te frena la ganancia.', tag: 'rentabilidad' },
               piso: 'La prueba simple: el negocio tiene que rendir bastante más que esa plata en un plazo fijo, porque tiene más riesgo y más trabajo.' };
    }""",
    },
    'flujo': {
        'titulo': 'Calculá si esta semana te alcanza la plata',
        'sub': 'Con lo que tenés hoy. Tus números no se guardan ni se envían.',
        'campos': [
            {'id': 'saldo', 'label': 'Plata que tenés hoy', 'tipo': 'pesos', 'ph': '3.500.000', 'req': True,
             'ayuda': 'Banco, Mercado Pago y efectivo.'},
            {'id': 'ent', 'label': 'Lo que vas a cobrar esta semana', 'tipo': 'pesos', 'ph': '9.000.000', 'req': True,
             'ayuda': 'Lo que vendés y lo que te acreditan las tarjetas y las apps en estos 7 días.'},
            {'id': 'sal', 'label': 'Lo que tenés que pagar esta semana', 'tipo': 'pesos', 'ph': '14.000.000', 'req': True,
             'ayuda': 'Proveedores, sueldos, alquiler, impuestos y cuotas.'},
        ],
        'vacio': 'Completá lo que tenés, lo que vas a cobrar y lo que tenés que pagar, y acá aparece cómo terminás la semana.',
        'calculo': """function (v, ri, h) {
      if (isNaN(v.saldo) || isNaN(v.ent) || isNaN(v.sal)) return { estado: 'vacio' };
      // Saldo final = saldo inicial + entradas − salidas
      var fin = v.saldo + v.ent - v.sal, filas = ['Entran ' + h.B(h.P(v.ent)) + ' y salen ' + h.B(h.P(v.sal))];
      var viz = { tipo: 'cascada', pasos: [{ t: 'Tenés hoy', v: v.saldo, tipo: 'base' }, { t: 'Entra', v: v.ent }, { t: 'Sale', v: -v.sal }, { t: fin >= 0 ? 'Terminás la semana con' : 'Te faltan', tipo: 'total' }] };
      if (fin >= 0) return { estado: 'lleno', t: 'Terminás la semana con', grande: h.P(fin), filas: filas, viz: viz,
               cta: { t: 'Esta semana llegás. ¿Y el mes que viene?', p: 'El diagnóstico te muestra si tu caja está ordenada o si vivís apagando incendios.', tag: 'caja-ok' },
               piso: 'Hacé la misma cuenta para las próximas semanas: así ves venir la semana corta antes de que llegue.' };
      return { estado: 'lleno', t: 'Esta semana te faltan', grande: h.P(-fin), filas: filas, viz: viz,
               cta: { t: '¿Te pasa seguido?', p: 'Si la plata no te alcanza semana por medio, no es mala suerte: algo en la caja está mal armado. El diagnóstico te muestra qué es.', tag: 'caja-falta' },
               piso: 'Resolvelo ahora, no el día del pago: adelantá un cobro o hablá con el proveedor para correr un pago.' };
    }""",
    },
    'capital': {
        'titulo': 'Calculá tu capital de trabajo',
        'sub': 'Con lo que tenés hoy. Tus números no se guardan ni se envían.',
        'campos': [
            {'id': 'caja', 'label': 'Plata que tenés hoy', 'tipo': 'pesos', 'ph': '1.300.000', 'req': True,
             'ayuda': 'Banco, Mercado Pago y efectivo.'},
            {'id': 'cobrar', 'label': 'Lo que te tienen que pagar', 'tipo': 'pesos', 'ph': '2.000.000', 'opc': True, 'ancho': False,
             'ayuda': 'Tarjetas y apps por acreditar, cheques y clientes.'},
            {'id': 'stock', 'label': 'Mercadería en stock', 'tipo': 'pesos', 'ph': '700.000', 'opc': True, 'ancho': False,
             'ayuda': 'A lo que te costó.'},
            {'id': 'deudas', 'label': 'Lo que tenés que pagar en el año', 'tipo': 'pesos', 'ph': '7.200.000', 'req': True,
             'ayuda': 'Proveedores, sueldos y cargas, impuestos y cuotas de préstamos.'},
        ],
        'vacio': 'Completá la plata que tenés y lo que tenés que pagar, y acá aparece tu capital de trabajo.',
        'calculo': """function (v, ri, h) {
      if (isNaN(v.caja) || !(v.deudas > 0)) return { estado: 'vacio' };
      // Capital de trabajo = activo corriente − pasivo corriente; prueba ácida = (activo corriente − stock) / pasivo corriente
      var stock = v.stock || 0, ac = v.caja + (v.cobrar || 0) + stock, ct = ac - v.deudas;
      var filas = ['Por cada $1 que debés tenés ' + h.B('$' + h.d2(ac / v.deudas))];
      if (stock > 0) filas.push('Sin contar el stock: ' + h.B('$' + h.d2((ac - stock) / v.deudas)));
      var cta = ct < 0
        ? { t: 'Te faltan ' + h.P(-ct) + ' para cubrir lo que debés.', p: 'Anda mientras se vende bien. El diagnóstico te muestra qué tan expuesto está tu negocio si las ventas bajan.', tag: 'capital-negativo' }
        : { t: 'Tenés ' + h.P(ct) + ' a favor. ¿Sabés cuánto te dura?', p: 'El diagnóstico te muestra si tu caja está ordenada o si esa plata ya tiene dueño.', tag: 'capital-ok' };
      var pasos = [{ t: 'Plata que tenés', v: v.caja, tipo: 'base' }];
      if (v.cobrar > 0) pasos.push({ t: 'Te tienen que pagar', v: v.cobrar });
      if (stock > 0) pasos.push({ t: 'Mercadería en stock', v: stock });
      pasos.push({ t: 'Lo que debés', v: -v.deudas }, { t: 'Capital de trabajo', tipo: 'total' });
      return { estado: 'lleno', t: ct >= 0 ? 'Tu capital de trabajo es' : 'Tu capital de trabajo es negativo', grande: h.P(ct), filas: filas, cta: cta,
               viz: { tipo: 'cascada', pasos: pasos },
               piso: ct >= 0 ? 'Antes de retirar o invertir, restá lo que vence en los próximos 30 días.'
                             : 'En gastronomía es común: se cobra rápido y a los proveedores se les paga a 30 días. Anda mientras se vende bien; si las ventas caen, no aparece la plata para pagar.' };
    }""",
    },
}


# Ejemplo precargado (21/09/2026): la calculadora arranca con el caso de la guía, así el resultado se ve
# desde el primer segundo. Mientras sean los números del ejemplo, el llamado queda genérico y no se mide.
EJEMPLOS = {
    'punto-de-equilibrio': ('una panadería', {'fijos': '6000000', 'var': '60', 'dias': '25'}, None),
    'costo-ingrediente': ('la nalga de una milanesa', {'kilo': '12000', 'rinde': '80', 'gramos': '200'}, None),
    'food-cost': ('una milanesa con puré', {'costo': '4145', 'precio': '16800'}, 'ri'),
    'precio': ('una milanesa con puré', {'costo': '4145', 'fc': '30'}, 'ri'),
    'actualizar': ('una milanesa con puré', {'c0': '4145', 'c1': '4445', 'precio': '16800'}, 'ri'),
    'margen': ('un producto que revendés', {'precio': '17500', 'costo': '10500'}, None),
    'eerr': ('un restaurante', {'ventas': '31500000', 'com': '1500000', 'cmv': '9700000', 'gastos': '14300000'}, None),
    'rentabilidad': ('un restaurante', {'ventas': '30000000', 'res': '4547500', 'inv': '120000000'}, None),
    'flujo': ('una semana de un restaurante', {'saldo': '3500000', 'ent': '9000000', 'sal': '14000000'}, None),
    'capital': ('un restaurante', {'caja': '1300000', 'cobrar': '2000000', 'stock': '700000', 'deudas': '7200000'}, None),
}


def valor_ej(tipo, x):
    return f'{int(x):,}'.replace(',', '.') if tipo == 'pesos' else x


def calc_html_de(clave, slug, origen=None):
    c = CALCULADORAS[clave]
    origen = origen or f'guia-{slug}-calculadora'
    e = html.escape
    ej_t, ej, ej_iva = EJEMPLOS[clave]
    assert set(ej) <= {f['id'] for f in c['campos']}, f'{clave}: el ejemplo tiene campos que no existen'
    campos = ''
    for f in c['campos']:
        fid = f"calc-{f['id']}"
        pre = f'<span aria-hidden="true">{e(f.get("pre", "$" if f["tipo"] == "pesos" else ""))}</span>' if f.get('pre') or f['tipo'] == 'pesos' else ''
        suf = f'<span aria-hidden="true">{e(f["sufijo"])}</span>' if f.get('sufijo') else ''
        modo = 'decimal' if f['tipo'] == 'pct' else 'numeric'
        largo = {'pct': 5, 'num': 4}.get(f['tipo'])
        valor = valor_ej(f['tipo'], ej[f['id']]) if f['id'] in ej else f.get('valor', '')
        attrs = (f' placeholder="{e(f["ph"])}"' if f.get('ph') else '') + (f' value="{e(valor)}"' if valor else '') \
            + (f' data-def="{e(f["valor"])}"' if f.get('valor') else '') \
            + (f' maxlength="{largo}"' if largo else '') + (f' aria-describedby="{fid}-a"' if f.get('ayuda') else '') \
            + (' data-req' if f.get('req') else '')
        opc = ' <span class="calc-opc">(opcional)</span>' if f.get('opc') else ''
        ayuda = f'\n              <p class="calc-ayuda" id="{fid}-a">{f["ayuda"]}</p>' if f.get('ayuda') else ''
        clase = 'calc-campo calc-ancho' if f.get('ancho', True) else 'calc-campo'
        campos += f"""            <div class="{clase}">
              <label for="{fid}">{e(f['label'])}{opc}</label>
              <div class="calc-caja">{pre}<input id="{fid}" type="text" inputmode="{modo}" autocomplete="off" data-tipo="{f['tipo']}"{attrs}>{suf}</div>{ayuda}
            </div>
"""
    if c.get('iva'):
        campos += f"""            <fieldset class="calc-campo calc-ancho">
              <legend>¿Cómo facturás?</legend>
              <div class="calc-seg">
                <label><input type="radio" name="calc-iva" value="mono"{'' if ej_iva == 'ri' else ' checked'}><span>Monotributo</span></label>
                <label><input type="radio" name="calc-iva" value="ri"{' checked' if ej_iva == 'ri' else ''}><span>Responsable inscripto</span></label>
              </div>
              <p class="calc-ayuda" id="calc-iva-a"{'' if ej_iva == 'ri' else ' hidden'}>{e(c['iva'])}</p>
            </fieldset>
"""
    return f"""      <section class="calc" id="calculadora" aria-labelledby="calc-t" data-calc="{e(clave)}">
        <div class="calc-in">
          <h2 class="calc-t" id="calc-t">{e(c['titulo'])}</h2>
          <p class="calc-sub">{e(c.get('sub', SUB_CALC))}</p>
          <div class="calc-ej" id="calc-ej"><span>Estos son los números de ejemplo de <strong>{e(ej_t)}</strong>.</span><button type="button" class="calc-ej-btn" id="calc-limpiar">Poner los míos</button></div>
          <form class="calc-campos" novalidate>
{campos}          </form>
        </div>
        <div class="calc-res">
          <p class="calc-vacio" id="calc-vacio">{e(c['vacio'])}</p>
          <p class="calc-error" id="calc-error" hidden></p>
          <div id="calc-lleno" hidden>
            <p class="calc-chip" id="calc-chip">Ejemplo</p>
            <p class="calc-res-t" id="calc-res-t"></p>
            <p class="calc-grande"><span id="calc-grande"></span> <span class="calc-u" id="calc-u"></span></p>
            <ul class="calc-filas" id="calc-filas"></ul>
            <div class="calc-viz" id="calc-viz" hidden></div>
            <p class="calc-piso" id="calc-piso"></p>
          </div>
          <p class="ec-sr" id="calc-sr" aria-live="polite"></p>
          <div class="calc-cta">
            <p class="calc-cta-t" id="calc-cta-t" hidden></p>
            <p id="calc-cta-p">{e(c.get('cta', CTA_CALC))}</p>
            <a class="btn" id="calc-cta-btn" href="/?origen={e(origen)}#diagnostico" data-base="{e(origen)}">Hacer el diagnóstico <span aria-hidden="true">→</span></a>
          </div>
        </div>
      </section>
"""


# Motor de las calculadoras. /*CALCULO*/ se reemplaza por la función de la receta.
CALC_JS = r"""  <script>
  (function () {
    var caja = document.getElementById('calculadora');
    if (!caja) return;
    var $ = function (id) { return document.getElementById(id); };
    var fmt = new Intl.NumberFormat('es-AR', { maximumFractionDigits: 0 });
    var fmt1 = new Intl.NumberFormat('es-AR', { maximumFractionDigits: 1 });
    var fmt2 = new Intl.NumberFormat('es-AR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    function redondo(x) { return Math.abs(x) >= 100000 ? Math.round(x / 1000) * 1000 : Math.round(x); }
    var h = {
      P: function (x) { var r = redondo(x); return (r < 0 ? '−$' : '$') + fmt.format(Math.abs(r)); },
      N: function (x) { return fmt.format(x); },
      pct: function (x) { return fmt1.format(x) + ' %'; },
      d1: function (x) { return fmt1.format(x); },
      d2: function (x) { return fmt2.format(x); },
      B: function (s) { return '<strong>' + s + '</strong>'; }
    };
    var calculo = /*CALCULO*/;
    // Dibujos del resultado: barra de cada $100, cascada (vendiste − costos = te quedó) y el cruce del punto de equilibrio.
    function dibujar(z) {
      if (z.tipo === 'barra') {
        var val = function (p) { return z.u === 'g' ? h.N(Math.round(p.v * 10)) + ' g' : '$' + h.d1(p.v); };
        var ref = z.ref ? '<div class="vz-refpista"><i class="vz-ref" style="left:' + z.ref[0] + '%;width:' + (z.ref[1] - z.ref[0]) + '%"></i></div>' : '';
        return '<p class="vz-titulo">' + z.titulo + '</p><div class="vz-barra">'
          + z.partes.map(function (p) { return '<i class="c-' + p.c + '" style="width:' + Math.max(0, Math.min(100, p.v)).toFixed(2) + '%"></i>'; }).join('')
          + '</div>' + ref + '<ul class="vz-ley">'
          + z.partes.map(function (p) { return '<li><i class="c-' + p.c + '"></i>' + p.t + ' <strong>' + val(p) + '</strong></li>'; }).join('') + '</ul>'
          + (z.ref ? '<p class="vz-nota">La rayita es la referencia de gastronomía: $' + z.ref[0] + ' a $' + z.ref[1] + ' de cada $100.</p>' : '');
      }
      if (z.tipo === 'cascada') {
        var run = 0, lo = 0, hi = 0;
        z.pasos.forEach(function (p) {
          var a, b;
          if (p.tipo === 'base') { a = 0; b = p.v; run = p.v; }
          else if (p.tipo === 'total') { a = 0; b = run; p.v = run; }
          else { a = run; b = run + p.v; run = b; }
          p.a = Math.min(a, b); p.b = Math.max(a, b);
          lo = Math.min(lo, p.a); hi = Math.max(hi, p.b);
        });
        var span = hi - lo || 1, pos = function (x) { return ((x - lo) / span * 100).toFixed(2); };
        return '<div class="vz-cas">' + z.pasos.map(function (p) {
          var tot = p.tipo === 'total', neg = p.v < 0;
          var c = p.tipo === 'base' ? 'base' : tot ? (neg ? 'neg' : 'queda') : (neg ? 'costo' : 'suma');
          var n = tot || p.tipo === 'base' ? h.P(p.v) : (neg ? '−' : '+') + h.P(Math.abs(p.v));
          return '<div class="vz-f' + (tot ? ' vz-tot' : '') + (tot && neg ? ' vz-rojo' : '') + '"><span class="vz-t">' + p.t + '</span><span class="vz-n">' + n + '</span>'
            + '<span class="vz-pista"><i class="c-' + c + '" style="left:' + pos(p.a) + '%;width:' + Math.max(0.8, (p.b - p.a) / span * 100).toFixed(2) + '%"></i>'
            + (lo < 0 ? '<b class="vz-cero" style="left:' + pos(0) + '%"></b>' : '') + '</span></div>';
        }).join('') + '</div>';
      }
      if (z.tipo === 'pe') {
        var x0 = 6, y0 = 142, w = 308, hh = 128, pe = z.F / (1 - z.cv), max = 2 * pe;
        var X = function (s) { return +(x0 + s / max * w).toFixed(1); }, Y = function (s) { return +(y0 - s / max * hh).toFixed(1); };
        var L = function (cl, a, b, c, d) { return '<line class="' + cl + '" x1="' + a + '" y1="' + b + '" x2="' + c + '" y2="' + d + '"/>'; };
        var T = function (cl, x, y, s, an) { return '<text class="' + cl + '" x="' + x + '" y="' + y + '"' + (an ? ' text-anchor="' + an + '"' : '') + '>' + s + '</text>'; };
        return '<p class="vz-titulo">Dónde se cruzan lo que vendés y lo que gastás en el mes</p>'
          + '<svg class="vz-pe" viewBox="0 0 320 166" role="img" aria-label="Gráfico: la línea de lo que vendés cruza la de tus costos en ' + z.etiqueta + '">'
          + L('l-eje', x0, y0, x0 + w, y0) + L('l-fijos', X(0), Y(z.F), X(max), Y(z.F))
          + L('l-cost', X(0), Y(z.F), X(max), Y(z.F + z.cv * max)) + L('l-ing', X(0), Y(0), X(max), Y(max))
          + L('l-guia', X(pe), Y(pe), X(pe), y0) + '<circle class="p-pe" cx="' + X(pe) + '" cy="' + Y(pe) + '" r="5"/>'
          + T('t-pe', X(pe) + 10, Y(pe) + 20, z.etiqueta)
          + T('t-zona', X(pe) - 8, y0 + 16, '← perdés', 'end') + T('t-zona', X(pe) + 8, y0 + 16, 'ganás →') + '</svg>'
          + '<ul class="vz-ley"><li><i class="c-queda"></i>Lo que vendés</li><li><i class="c-base"></i>Tus costos</li><li><i class="vz-guion"></i>Gastos fijos</li></ul>';
      }
      return '';
    }
    var inputs = [].slice.call(caja.querySelectorAll('input[data-tipo]'));
    function num(v) {
      var d = String(v || '').replace(/\./g, '').replace(',', '.').replace(/[^\d.]/g, '');
      return d ? parseFloat(d) : NaN;
    }
    // Puntos de miles mientras se escribe, sin que el cursor salte al final
    function miles(input) {
      var v = input.value, pos = input.selectionStart || 0;
      var antes = v.slice(0, pos).replace(/\D/g, '').length;
      var d = v.replace(/\D/g, '').replace(/^0+(?=\d)/, '').slice(0, 12);
      var nuevo = d ? fmt.format(+d) : '';
      input.value = nuevo;
      var i = 0, c = 0;
      while (i < nuevo.length && c < antes) { if (/\d/.test(nuevo.charAt(i))) c++; i++; }
      try { input.setSelectionRange(i, i); } catch (e) {}
    }
    function leer() {
      var v = {};
      inputs.forEach(function (i) { v[i.id.slice(5)] = i.value.trim() === '' ? NaN : num(i.value); });
      return v;
    }
    // El llamado al diagnóstico habla del número que la persona acaba de sacar, y el origen del lead
    // lleva qué le dio (ej. guia-flujo-de-caja-calculadora-caja-falta): Manuel lo ve antes de la llamada.
    // Nunca el número en la URL: solo la etiqueta del caso.
    var ctaP = $('calc-cta-p'), ctaBase = ctaP.textContent, btn = $('calc-cta-btn');
    function ctaDe(c) {
      $('calc-cta-t').hidden = !c;
      $('calc-cta-t').textContent = c ? c.t : '';
      ctaP.textContent = c ? c.p + ' Son 3 minutos y 12 preguntas, gratis.' : ctaBase;
      btn.href = '/?origen=' + btn.dataset.base + (c ? '-' + c.tag : '') + '#diagnostico';
    }
    // Mientras estén los números del ejemplo: chip "Ejemplo", llamado genérico y sin medir el uso.
    var ejemplo = !!$('calc-ej');
    function propios() {
      if (!ejemplo) return;
      ejemplo = false;
      $('calc-ej').hidden = true;
    }
    var medido = false, espera;
    function calcular() {
      var iva = caja.querySelector('input[name="calc-iva"]:checked'), ri = !!iva && iva.value === 'ri';
      if ($('calc-iva-a')) $('calc-iva-a').hidden = !ri;
      clearTimeout(espera);
      var r = calculo(leer(), ri, h) || { estado: 'vacio' };
      $('calc-vacio').hidden = r.estado !== 'vacio';
      $('calc-lleno').hidden = r.estado !== 'lleno';
      $('calc-error').hidden = r.estado !== 'error';
      if (r.estado === 'error') $('calc-error').textContent = r.error;
      ctaDe(r.estado === 'lleno' && !ejemplo ? r.cta : null);
      $('calc-chip').hidden = !ejemplo;
      if (r.estado !== 'lleno') { $('calc-sr').textContent = r.estado === 'error' ? r.error : ''; return; }
      $('calc-res-t').textContent = r.t;
      $('calc-grande').textContent = r.grande;
      $('calc-u').textContent = r.unidad || '';
      $('calc-filas').innerHTML = (r.filas || []).map(function (f) { return '<li>' + f + '</li>'; }).join('');
      $('calc-piso').textContent = r.piso || '';
      $('calc-piso').hidden = !r.piso;
      $('calc-viz').innerHTML = r.viz ? dibujar(r.viz) : '';
      $('calc-viz').hidden = !r.viz;
      if (ejemplo) return;
      espera = setTimeout(function () {
        $('calc-sr').textContent = r.t + ' ' + r.grande + (r.unidad ? ' ' + r.unidad : '') + '.';
        if (!medido) {
          medido = true;
          try { if (typeof gtag === 'function') gtag('event', 'calculadora_uso', { calculadora: caja.dataset.calc, caso: (r.cta && r.cta.tag) || '', iva: iva ? (ri ? 'ri' : 'mono') : 'no_aplica' }); } catch (e) {}
        }
      }, 1200);
    }
    inputs.forEach(function (i) {
      // Con el ejemplo cargado, al tocar un campo se selecciona el número: lo que escribas lo reemplaza.
      i.addEventListener('focus', function () { if (ejemplo) setTimeout(function () { try { i.select(); } catch (e) {} }, 0); });
      i.addEventListener('input', function () {
        propios();
        if (i.dataset.tipo === 'pesos') miles(i);
        else if (i.dataset.tipo === 'pct') i.value = i.value.replace(/[^\d,]/g, '');
        else i.value = i.value.replace(/\D/g, '');
        calcular();
      });
    });
    [].slice.call(caja.querySelectorAll('input[name="calc-iva"]')).forEach(function (r) { r.addEventListener('change', function () { propios(); calcular(); }); });
    if ($('calc-limpiar')) $('calc-limpiar').addEventListener('click', function () {
      inputs.forEach(function (i) { i.value = i.dataset.def || ''; });
      var mono = caja.querySelector('input[name="calc-iva"][value="mono"]');
      if (mono) mono.checked = true;
      propios();
      calcular();
      inputs[0].focus();
    });
    [].slice.call(caja.querySelectorAll('.calc-caja')).forEach(function (c) { c.addEventListener('click', function () { c.querySelector('input').focus(); }); });
    caja.querySelector('form').addEventListener('submit', function (e) { e.preventDefault(); });
    // En celular el resultado queda debajo de los campos: la primera vez que aparece, al salir de un
    // campo necesario, la página baja sola lo justo para mostrarlo (una sola vez, para no pelear con quien sigue).
    var mostrado = false;
    [].slice.call(caja.querySelectorAll('input[data-req]')).forEach(function (i) {
      i.addEventListener('change', function () {
        if (mostrado || $('calc-lleno').hidden || window.innerWidth >= 768) return;
        var r = caja.querySelector('.calc-res').getBoundingClientRect();
        if (r.top < window.innerHeight - 160) return;
        mostrado = true;
        var quieto = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        // Solo lo justo para que asome el número grande abajo: el campo que sigue queda a la vista.
        window.scrollTo({ top: window.scrollY + r.top - (window.innerHeight - 170), behavior: quieto ? 'auto' : 'smooth' });
      });
    });
    calcular();
  })();
  </script>"""


def calc_js(clave):
    return '\n' + CALC_JS.replace('/*CALCULO*/', CALCULADORAS[clave]['calculo'])


# Barra fija abajo (celular y tablet). Se muestra al pasar la cabecera de la guía y se esconde
# mientras se ve la calculadora u otro llamado al diagnóstico (llamado del medio o banda final).
BARRA_JS = """  <script>
  (function () {
    var barra = document.getElementById('barra-dx'), cab = document.querySelector('.guia-cab');
    if (!barra || !cab || !('IntersectionObserver' in window)) return;
    var pasoCab = false, otros = new Set();
    function pintar() {
      var on = pasoCab && otros.size === 0;
      barra.classList.toggle('on', on);
      document.body.classList.toggle('barra-visible', on);
      barra.setAttribute('aria-hidden', on ? 'false' : 'true');
      barra.querySelector('a').tabIndex = on ? 0 : -1;
    }
    new IntersectionObserver(function (e) {
      pasoCab = !e[0].isIntersecting && e[0].boundingClientRect.top < 0; pintar();
    }).observe(cab);
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) otros.add(e.target); else otros.delete(e.target); });
      pintar();
    });
    [].slice.call(document.querySelectorAll('.calc, .cta-medio, main .cta')).forEach(function (el) { obs.observe(el); });
    pintar();
  })();
  </script>"""


def minutos(g):
    texto = re.sub(r'<[^>]+>', ' ', g['cuerpo']) + ' ' + ' '.join(x['q'] + ' ' + x['a'] for x in g.get('faq', []))
    return max(1, round(len(texto.split()) / 200))


def incluye(g):
    c = g['cuerpo']
    out = []
    if 'class="formula"' in c or 'class="ecuacion"' in c:
        out.append('Fórmula')
    if re.search(r'<h[23]>Ejemplo', c):
        out.append('Ejemplo')
    if 'Excel</h2>' in c:
        out.append('Excel')
    return out


def slug_texto(t):
    import unicodedata
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:60]


def con_ids(cuerpo):
    """Pone id a cada h2 y devuelve la lista para el índice de la guía."""
    vistos, toc = set(), []

    def poner(m):
        texto = re.sub(r'<[^>]+>', '', m.group(1))
        base = slug_texto(texto) or 'seccion'
        ident, n = base, 2
        while ident in vistos:
            ident, n = f'{base}-{n}', n + 1
        vistos.add(ident)
        toc.append((ident, texto))
        return f'<h2 id="{ident}">{m.group(1)}</h2>'

    return re.sub(r'<h2>(.*?)</h2>', poner, cuerpo), toc


def tarjeta(g, problema=None):
    etiquetas = ''.join(f'<span>{x}</span>' for x in incluye(g))
    claves = ' '.join(g.get('resumen', []) + [x['q'] for x in g.get('faq', [])] + [g['h1'], g['eje']]
                      + ([problema['titulo']] if problema else []))
    return (f'      <li data-claves="{html.escape(claves)}">'
            f'<a href="/guias/{g["slug"]}"><span class="ico">{svg_icono(g["eje"])}</span>'
            f'<strong>{html.escape(g["miga"])}</strong>'
            f'<span class="desc">{html.escape(g["description"])}</span>'
            f'<span class="meta">{etiquetas}<span>{minutos(g)} min</span></span></a></li>\n')


OG_DIR = ROOT / 'tools' / 'og'

# Índice lateral de la guía: marca en azul la sección que se está leyendo.
SCROLLSPY = """  <script>
  (function () {
    var links = [].slice.call(document.querySelectorAll('.indice-guia a'));
    if (!links.length || !('IntersectionObserver' in window)) return;
    var mapa = {};
    links.forEach(function (a) { mapa[a.getAttribute('href').slice(1)] = a; });
    var obs = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (e) {
        if (!e.isIntersecting || !mapa[e.target.id]) return;
        links.forEach(function (a) { a.classList.remove('activo'); });
        mapa[e.target.id].classList.add('activo');
      });
    }, { rootMargin: '0px 0px -70% 0px' });
    Object.keys(mapa).forEach(function (id) { var h = document.getElementById(id); if (h) obs.observe(h); });
  })();
  </script>"""


# Descargas a cambio del WhatsApp. Una guía la activa con "descarga": "<clave>" en su META
# y el bloque va justo después de la sección "...Excel</h2>". El lead viaja al mismo Apps Script
# que el diagnóstico (index.html, SHEET_WEBHOOK_URL) con origen guia-<slug>-excel.
# El archivo queda en una URL pública: el WhatsApp se pide, pero no es un bloqueo real.
DESCARGAS = {
    'ficha-costo-plato': {
        'titulo': 'Descargá la calculadora de costos en Excel',
        'linea': 'Insumos con la merma ya cargada, recetas, márgenes sin IVA y control de desperdicio.',
        'archivo': '/descargas/calculadora-de-costos-y-margenes.xlsx',
        'nombre': 'Calculadora-de-costos-y-margenes-Orden-Financiero.xlsx',
        'evento': 'calculadora_excel_descarga',
        'cosa': 'la calculadora',
        'tipo': 'Excel gratis · 6 hojas',
        # Mermas reales de la hoja "Mermas por producto" (papa 15 %, lomo 20 %, salmón entero 50 %)
        'hoja': {'cab': ('Insumo', 'Merma', 'Para 200 g'),
                 'filas': [('Papa', '15 %', '235 g'), ('Lomo (vacuno)', '20 %', '250 g'), ('Salmón (entero)', '50 %', '400 g')],
                 'total': ('Y 273 más', '', ''),
                 'pestanas': ['Insumos', 'Recetas', 'Márgenes', 'Mermas', 'Desperdicio']},
        'trae': ['276 insumos con la merma de referencia ya cargada.',
                 'Recetas con costo por porción: la merma se suma sola.',
                 'Márgenes por producto sin IVA, si sos responsable inscripto o monotributista.',
                 'Control de desperdicio en pesos e instrucciones paso a paso.'],
    },
    # 14/10/2026: lead de la guía de fórmulas financieras (post de Instagram de las 10 fórmulas).
    # El archivo sale de tools/excel_formulas.py; los resultados de la vista previa son los del ejemplo.
    'formulas-financieras': {
        'titulo': 'Descargá las 10 fórmulas en Excel',
        'linea': 'Cargás tus números una vez y te calcula las 10, con una frase que te dice cómo leer cada resultado.',
        'archivo': '/descargas/10-formulas-financieras-restaurante.xlsx',
        'nombre': '10-formulas-financieras-Orden-Financiero.xlsx',
        'evento': 'formulas_excel_descarga',
        'cosa': 'la planilla',
        'tipo': 'Excel gratis · 2 hojas',
        'hoja': {'cab': ('Fórmula', 'Da', 'Lectura'),
                 'filas': [('Margen bruto', '70 %', 'Bien'), ('Prueba ácida', '1,2', 'Cubierto'), ('TIR', '34,9 %', 'Conviene')],
                 'total': ('Y 7 más', '', ''),
                 'pestanas': ['Las 10 fórmulas', 'Tus números']},
        'trae': ['Las 10 fórmulas ya armadas: no tenés que escribir ninguna.',
                 'Una frase al lado de cada resultado que te dice si está bien o hay que mirarlo.',
                 'VPN y TIR para decidir una inversión antes de hacerla.',
                 'Viene con un restaurante de ejemplo cargado: cambiás las celdas celestes por las tuyas.'],
    },
}

# Mismo endpoint y validación de WhatsApp que el diagnóstico de index.html. El payload va
# marcado con tipo "descarga": el Apps Script (versión 2026-09-15-descargas) lo guarda en la
# pestaña "Descarga de Excel", manda un mail corto y no arma presentación.
# 14/10/2026: WhatsApp con país, con el mismo módulo que la home (/js/whatsapp.js). Las
# reglas de números de cada país bajan cuando la caja se acerca a la pantalla.
DESCARGA_JS = r"""  <script src="/js/whatsapp.js"></script>
  <script>
  (function () {
    var WEBHOOK = 'https://script.google.com/macros/s/AKfycbw_4OP8ve0fKfP9M3VtCvRvmDG395PVzHUNOYqAH55FmVxaD93VNg8QfjDayOK-xVr_Ng/exec';
    var TIMEOUT_MS = 6000;
    function track(ev, props) { try { if (typeof gtag === 'function') gtag('event', ev, props || {}); } catch (e) {} }
    // Igual que en index.html: si /js/whatsapp.js no cargara, la descarga sigue andando
    // (número argentino de 10 dígitos o cualquiera con +código, sin revisar el país)
    var WA = window.OFWhatsApp || {
      montar: function () {}, cargar: function () {},
      revisar: function (input) {
        var v = String(input.value || '').trim(), d = v.replace(/\D/g, '');
        if (!d) return { ok: false, motivo: 'vacio' };
        if (!/^\+/.test(v)) d = d.length === 10 ? '549' + d : '';
        return (d.length >= 8 && d.length <= 15) ? { ok: true, digits: d, display: '+' + d, pais: '', verificado: 'sin_chequear' } : { ok: false, motivo: 'largo' };
      },
      mensaje: function (r, vacio) { return r.motivo === 'vacio' ? vacio : 'Revisá el número: código de área y número, 10 dígitos en total (ej. 221 555 0000).'; },
      pista: function () { return 'Código de área y número, sin el 0 ni el 15.'; }
    };
    // Misma atribución que la home (clave of_atrib_v1 por pestaña)
    function atribucion() {
      var KEY = 'of_atrib_v1';
      try { var a = JSON.parse(sessionStorage.getItem(KEY) || 'null'); if (a) return a; } catch (e) {}
      var q = new URLSearchParams(location.search);
      var limpio = function (v) { return (v || '').trim().slice(0, 100); };
      var referrer = '';
      try { if (document.referrer) { var u = new URL(document.referrer); if (u.hostname !== location.hostname) referrer = u.origin; } } catch (e) {}
      var b = { utm_source: limpio(q.get('utm_source')), utm_medium: limpio(q.get('utm_medium')), utm_campaign: limpio(q.get('utm_campaign')),
                utm_content: limpio(q.get('utm_content')), origen: limpio(q.get('origen')), referrer: referrer };
      try { sessionStorage.setItem(KEY, JSON.stringify(b)); } catch (e) {}
      return b;
    }
    function armarPayload(p, origen, archivo, trampa) {
      var at = atribucion();
      return {
        tipo: 'descarga',
        leadId: Date.now() + '-' + Math.random().toString(36).slice(2, 8),
        timestamp: new Date().toISOString(),
        whatsapp: p.digits, origen: origen, archivo: archivo,
        whatsappPais: p.pais || '', whatsappDisplay: p.display || '', whatsappVerificado: p.verificado || 'sin_chequear',
        campo_extra: trampa,
        utm_source: at.utm_source, utm_medium: at.utm_medium, utm_campaign: at.utm_campaign,
        utm_content: at.utm_content, referrer: at.referrer
      };
    }
    // Un intento con tiempo máximo; {ok:true} o {ok:false, tipo} como enviarUnaVez de la home
    function enviar(payload) {
      var ctrl = ('AbortController' in window) ? new AbortController() : null;
      var reloj = setTimeout(function () { if (ctrl) ctrl.abort(); }, TIMEOUT_MS);
      return fetch(WEBHOOK, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify(payload), signal: ctrl ? ctrl.signal : undefined })
        .then(function (r) { return r.ok ? r.json().catch(function () { return Promise.reject({ tipo: 'respuesta_invalida' }); }) : Promise.reject({ tipo: 'respuesta_invalida' }); })
        .then(function (j) { return (j && j.ok === true) ? { ok: true } : Promise.reject({ tipo: (j && j.error) ? 'rechazado' : 'respuesta_invalida' }); })
        .catch(function (e) { return { ok: false, tipo: (e && e.tipo) || (e && e.name === 'AbortError' ? 'timeout' : 'red') }; })
        .then(function (res) { clearTimeout(reloj); return res; });
    }
    function bajar(url, nombre) {
      var a = document.createElement('a');
      a.href = url; a.download = nombre; a.hidden = true;
      document.body.appendChild(a); a.click();
      setTimeout(function () { a.remove(); }, 1000);
    }
    function recordada(clave) { try { return localStorage.getItem(clave) === '1'; } catch (e) { return false; } }
    function recordar(clave) { try { localStorage.setItem(clave, '1'); } catch (e) {} }
    function link(caja, texto, clase) {
      var a = document.createElement('a');
      a.href = caja.dataset.archivo; a.download = caja.dataset.nombre; a.textContent = texto;
      if (clase) a.className = clase;
      return a;
    }

    [].slice.call(document.querySelectorAll('.descarga[data-descarga]')).forEach(function (caja) {
      var clave = 'of_descarga_' + caja.dataset.descarga;
      var form = caja.querySelector('.descarga-campos');
      var input = caja.querySelector('input[type="tel"]');
      var pais = caja.querySelector('.wa-pais select');
      var hint = caja.querySelector('.descarga-hint');
      var err = caja.querySelector('.descarga-error');
      var btn = caja.querySelector('.descarga-btn');
      var listo = caja.querySelector('.descarga-listo');

      function mostrarListo(repetida) {
        form.hidden = true;
        listo.textContent = '';
        var t = document.createElement('strong');
        var p = document.createElement('p');
        if (repetida) {
          t.textContent = 'Ya descargaste ' + caja.dataset.cosa + ' en esta computadora.';
          var b = link(caja, 'Descargar de nuevo', 'descarga-btn');
          b.addEventListener('click', function () { track(caja.dataset.evento, { descarga: caja.dataset.descarga, modo: 'repetida' }); });
          listo.appendChild(t); listo.appendChild(b);
          return;
        }
        t.textContent = '¡Listo!';
        p.appendChild(document.createTextNode('Si no se bajó, '));
        p.appendChild(link(caja, 'tocá acá'));
        p.appendChild(document.createTextNode('.'));
        listo.appendChild(t); listo.appendChild(p);
      }

      if (recordada(clave)) { mostrarListo(true); return; }

      WA.montar(pais, input);
      hint.textContent = WA.pista(input);
      // Las reglas de cada país bajan cuando la caja se acerca a la pantalla
      if ('IntersectionObserver' in window) {
        var obs = new IntersectionObserver(function (es) {
          if (es.some(function (x) { return x.isIntersecting; })) { WA.cargar(); obs.disconnect(); }
        }, { rootMargin: '600px 0px' });
        obs.observe(caja);
      } else { WA.cargar(); }

      var btnTexto = btn.innerHTML;
      function marcarError(p) {
        input.setAttribute('aria-invalid', 'true');
        err.textContent = WA.mensaje(p, 'Escribí tu WhatsApp para descargar ' + caja.dataset.cosa + '.');
        // Número "dudoso": el botón dice lo que va a pasar si la persona sigue igual
        if (p.motivo === 'dudoso') btn.innerHTML = 'Mi número está bien <span aria-hidden="true">↓</span>';
      }
      input.addEventListener('input', function () {
        input.removeAttribute('aria-invalid');
        err.textContent = '';
        hint.textContent = WA.pista(input);
        if (!btn.disabled) btn.innerHTML = btnTexto;
      });
      // Al salir del campo se avisa lo que seguro está mal; "no parece de tu país" espera al botón
      input.addEventListener('blur', function () {
        if (!input.value.trim() || input.disabled) return;
        var p = WA.revisar(input, false);
        if (!p.ok && p.motivo !== 'dudoso') marcarError(p);
      });

      form.addEventListener('submit', function (e) {
        e.preventDefault();
        // true: si el número "no parece" del país, el segundo toque al botón lo confirma
        var p = WA.revisar(input, true);
        if (!p.ok) {
          marcarError(p);
          if (p.motivo === 'dudoso') track('descarga_wa_dudoso', { descarga: caja.dataset.descarga, pais: p.pais || '' });
          input.focus();
          return;
        }
        var trampa = (form.querySelector('.campo-extra') || {}).value || '';
        btn.disabled = true; input.disabled = true; if (pais) pais.disabled = true;
        btn.textContent = 'Preparando la descarga…';
        enviar(armarPayload(p, caja.dataset.origen, caja.dataset.nombre, trampa)).then(function (res) {
          // Si el lead no se guardó, igual se descarga: se mide el error, no se castiga al usuario
          if (!res.ok) track('descarga_lead_error', { descarga: caja.dataset.descarga, tipo: res.tipo });
          bajar(caja.dataset.archivo, caja.dataset.nombre);
          track(caja.dataset.evento, { descarga: caja.dataset.descarga, modo: 'nueva', lead: res.ok ? 'guardado' : 'error', wa_pais: p.pais || '', wa_verificado: p.verificado || '' });
          recordar(clave);
          mostrarListo(false);
        });
      });
    });
  })();
  </script>"""


def bloque_descarga(clave, slug):
    d = DESCARGAS[clave]
    e = html.escape
    uid = f'descarga-{clave}'
    h = d['hoja']
    fila = lambda cls, n, celdas: (f'<div class="fila{cls}"><span>{n}</span>'
                                   + ''.join(f'<span>{e(c)}</span>' for c in celdas) + '</div>')
    filas = [h['cab']] + h['filas'] + [h['total']]
    hoja = (f'<div class="barra"><i></i><i></i><i></i><span>{e(d["nombre"])}</span></div>'
            + fila(' letras', '', ('A', 'B', 'C'))
            + ''.join(fila(' cab' if i == 0 else (' total' if i == len(filas) - 1 else ''), i + 1, f) for i, f in enumerate(filas))
            + '<div class="pestanas">' + ''.join(('<span class="on">' if i == 0 else '<span>') + e(p) + '</span>'
                                                 for i, p in enumerate(h['pestanas'])) + '</div>')
    trae = ''.join(f'<li>{e(x)}</li>' for x in d['trae'])
    icono = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
             '<polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="16" y2="17"/></svg>')
    return f"""<aside class="descarga" id="{uid}" aria-labelledby="{uid}-t" data-descarga="{e(clave)}" data-archivo="{e(d['archivo'])}" data-nombre="{e(d['nombre'])}" data-origen="guia-{e(slug)}-excel" data-evento="{e(d['evento'])}" data-cosa="{e(d['cosa'])}">
      <div class="descarga-arriba">
        <p class="descarga-tipo">{icono}{e(d['tipo'])}</p>
        <h3 class="descarga-t" id="{uid}-t">{e(d['titulo'])}</h3>
        <p class="descarga-linea">{e(d['linea'])}</p>
      </div>
      <div class="descarga-abajo">
        <div class="descarga-hoja" aria-hidden="true">{hoja}</div>
        <ul class="descarga-trae" aria-label="Qué trae el archivo">{trae}</ul>
      </div>
      <div class="descarga-form">
        <form class="descarga-campos" novalidate>
          <p class="form-t">Bajala ahora</p>
          <p class="form-sub">Dejanos tu WhatsApp y se descarga al instante.</p>
          <label for="{uid}-wa">Tu WhatsApp</label>
          <div class="wa-campo">
            <div class="wa-pais">
              <select id="{uid}-pais" aria-label="País de tu WhatsApp"></select>
              <span class="wa-pais-v" aria-hidden="true">AR +54</span>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"/></svg>
            </div>
            <input type="tel" id="{uid}-wa" name="tel" autocomplete="tel" inputmode="tel" enterkeyhint="send" placeholder="221 555 0000" required aria-describedby="{uid}-hint {uid}-err">
          </div>
          <p class="descarga-hint" id="{uid}-hint">Código de área y número, sin el 0 ni el 15.</p>
          <p class="descarga-error" id="{uid}-err" role="alert"></p>
          <input class="campo-extra" type="text" name="campo_extra" tabindex="-1" autocomplete="off" aria-hidden="true">
          <button type="submit" class="descarga-btn">Descargar Excel gratis <span aria-hidden="true">↓</span></button>
          <p class="descarga-priv">Te escribimos solo por temas de tu negocio. Nada de spam. <a href="/privacidad">Privacidad</a></p>
        </form>
        <div class="descarga-listo" aria-live="polite"></div>
      </div>
    </aside>"""


def con_descarga(g):
    """Inserta el bloque de descarga después de la sección de Excel. Devuelve (cuerpo, script)."""
    cuerpo, clave = g['cuerpo'], g.get('descarga')
    if not clave:
        return cuerpo, ''
    assert clave in DESCARGAS, f"{g['slug']}: descarga desconocida {clave}"
    m = re.search(r'<h2>[^<]*Excel</h2>', cuerpo)
    assert m, f"{g['slug']}: la descarga necesita una sección '...Excel</h2>'"
    sig = cuerpo.find('<h2>', m.end())
    pos = sig if sig > -1 else len(cuerpo)
    return cuerpo[:pos] + bloque_descarga(clave, g['slug']) + '\n\n    ' + cuerpo[pos:], '\n' + DESCARGA_JS


def plantilla_og(g, problema):
    """HTML de 1200x630 para sacar la imagen de la guía con Chrome headless.
    Fondo navy liso; un solo toque lima (el eyebrow)."""
    etiquetas = ' · '.join(incluye(g) + [f'{minutos(g)} min de lectura'])
    return f"""<!DOCTYPE html>
<html lang="es-AR"><head><meta charset="UTF-8"><style>
{TOKENS}
  :root {{ --lima: #A3E635; --secondary-dark: #A3ADC2; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1200px; height: 630px; overflow: hidden; }}
  body {{ font-family: 'Inter', system-ui, sans-serif; background: var(--navy); color: var(--w); position: relative; }}
  .marca {{ position: absolute; left: 80px; top: 72px; display: flex; align-items: center; gap: 16px; font-size: 34px; font-weight: 600; letter-spacing: -0.01em; }}
  .isotipo {{ width: 56px; height: 56px; border-radius: 12px; background: var(--w); display: flex; align-items: center; justify-content: center; }}
  .isotipo svg {{ width: 30px; height: 30px; }}
  .contenido {{ position: absolute; left: 80px; right: 150px; top: 200px; }}
  .eyebrow {{ font-size: 22px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; margin-bottom: 22px; color: var(--lima); }}
  h1 {{ font-size: 64px; line-height: 1.08; font-weight: 600; letter-spacing: -0.02em; }}
  .pie {{ position: absolute; left: 80px; right: 80px; bottom: 64px; display: flex; justify-content: space-between; align-items: center; font-size: 24px; font-weight: 600; }}
  .chip {{ background: rgba(255,255,255,0.08); border: 2px solid rgba(255,255,255,0.18); border-radius: 999px; padding: 8px 20px; }}
  .url {{ color: var(--secondary-dark); }}
</style></head><body>
  <div class="marca"><span class="isotipo"><svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="7" stroke="#7DB1F4" stroke-width="4"/><circle cx="12" cy="12" r="7" stroke="#0C66E4" stroke-width="4" stroke-dasharray="33 44" transform="rotate(-90 12 12)"/></svg></span>ordenfinanciero.</div>
  <div class="contenido">
    <p class="eyebrow">Guía · {html.escape(problema['corto'])}</p>
    <h1>{html.escape(g['title'])}</h1>
  </div>
  <div class="pie"><span class="chip">{html.escape(etiquetas)}</span><span class="url">ordenfinanciero.com/guias</span></div>
</body></html>
"""


def fecha_larga(iso):
    a, m, d = iso.split('-')
    return f'{int(d)} de {MESES[int(m) - 1]} de {a}'


def leer_guias():
    guias = []
    for f in sorted(SRC.glob('*.html')):
        texto = f.read_text(encoding='utf-8')
        meta = json.loads(re.match(r'<!--META\s*(\{.*?\})\s*-->', texto, re.S).group(1))
        meta['slug'] = f.stem
        meta['cuerpo'] = con_manana(con_formulas(texto.split('-->', 1)[1].strip()))
        guias.append(meta)
    guias.sort(key=lambda g: g['orden'])
    return guias


def cta_final(origen, general=False):
    """Banda azul del diagnóstico. En las guías va antes de las preguntas frecuentes (21/09/2026):
    al fondo de la página, después de la FAQ y de "Seguí leyendo", casi nadie llegaba."""
    # La oferta es gastronomica (decision del dueño, 14/09): las guias generales lo dicen en el cierre.
    if general:
        t = '¿Tenés un negocio gastronómico?'
        p = 'En 3 minutos sabés por dónde se le escapa la plata: 12 preguntas gratis y el puntaje de los cuatro eslabones al instante.'
    else:
        t = '¿Por dónde se le escapa la plata a tu negocio?'
        p = 'Hacé el diagnóstico gratis: 12 preguntas, 3 minutos y el puntaje de los cuatro eslabones al instante.'
    return f"""  <aside class="cta">
    <p class="cta-t">{t}</p>
    <p>{p}</p>
    <a class="btn" href="/?origen={origen}#diagnostico">Hacer el diagnóstico · 3 min <span aria-hidden="true">→</span></a>
  </aside>
"""


def barra_html(slug):
    return (f'<div class="barra-dx" id="barra-dx" aria-hidden="true"><p><strong>Diagnóstico gratis</strong>'
            f'<span>12 preguntas · 3 min</span></p>'
            f'<a class="btn" href="/?origen=guia-{slug}-barra#diagnostico" tabindex="-1">Hacerlo ahora <span aria-hidden="true">→</span></a></div>\n'
            + BARRA_JS + '\n')


def pagina(*, title, description, path, og_type, ld, cuerpo, cta_origen, cta_general=False, main_clase='', og_image=None, view_content=None, cta_abajo=True, barra=''):
    url = BASE + path
    e = html.escape
    og = BASE + (og_image or '/og-image.png')
    pixel = PIXEL
    if view_content:
        pixel += f"\n<script>if (typeof fbq === 'function') fbq('track', 'ViewContent', {{ content_name: '{view_content}' }});</script>"
    main_attr = f' class="{main_clase}"' if main_clase else ''
    guias_actual = ' aria-current="page"' if path == '/guias' else ' aria-current="true"'
    cta = cta_final(cta_origen, cta_general) if cta_abajo else ''
    return f"""<!DOCTYPE html>
<html lang="es-AR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="es_AR">
<meta property="og:site_name" content="Orden Financiero">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#0D2B6B">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
{GA}
{pixel}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{CSS}</style>
</head>
<body>
{PIXEL_NOSCRIPT}
<!-- Generado por tools/build_guias.py: editar la fuente en tools/guias/, no este archivo -->
<header>
  <div class="head-in">
    {BRAND}
    <nav class="head-links" aria-label="Principal">
      <a href="/#que-analizamos">El diagnóstico</a>
      <a href="/#metodo">El programa</a>
      <a href="/#manuel">Quién está detrás</a>
      <a href="/guias"{guias_actual}>Guías</a>
    </nav>
    <div class="head-right">
      <a class="head-cta" href="/?origen={cta_origen}#diagnostico">Hacer el diagnóstico · 3 min</a>
      <button class="head-burger" id="head-burger" type="button" aria-label="Abrir menú" aria-expanded="false" aria-controls="head-menu">
        <svg class="ico-abrir" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/></svg>
        <svg class="ico-cerrar" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>
      </button>
    </div>
  </div>
  <div class="head-menu" id="head-menu" hidden>
    <a href="/#que-analizamos">El diagnóstico</a>
    <a href="/#metodo">El programa</a>
    <a href="/#manuel">Quién está detrás</a>
    <a href="/guias"{guias_actual}>Guías</a>
  </div>
<script>
(function () {{
  var boton = document.getElementById('head-burger'), menu = document.getElementById('head-menu');
  if (!boton || !menu) return;
  function track(ev, props) {{ try {{ if (typeof gtag === 'function') gtag('event', ev, props || {{}}); }} catch (e) {{}} }}
  function cerrar() {{ if (menu.hidden) return; menu.hidden = true; boton.setAttribute('aria-expanded', 'false'); boton.setAttribute('aria-label', 'Abrir menú'); }}
  boton.addEventListener('click', function (e) {{
    e.stopPropagation();
    var abrir = menu.hidden;
    menu.hidden = !abrir;
    boton.setAttribute('aria-expanded', String(abrir));
    boton.setAttribute('aria-label', abrir ? 'Cerrar menú' : 'Abrir menú');
    if (abrir) track('nav_menu_open', {{ desde: 'guias' }});
  }});
  document.addEventListener('click', function (e) {{ if (!e.target.closest('header')) cerrar(); }});
  document.addEventListener('keydown', function (e) {{ if (e.key === 'Escape') cerrar(); }});
  window.addEventListener('resize', function () {{ if (window.innerWidth > 1099) cerrar(); }});
  [].slice.call(document.querySelectorAll('header a[href^="/#"]')).forEach(function (a) {{
    a.addEventListener('click', function () {{ track('nav_home_desde_guias', {{ destino: a.getAttribute('href') }}); }});
  }});
}})();
</script>
</header>
<main{main_attr}>
{cuerpo}
{cta}</main>
{barra}
<footer>
  <div class="foot-in">
    <nav aria-label="Pie">
      <a href="/">Inicio</a>
      <a href="/guias">Guías</a>
      <a href="/calculadoras">Calculadoras</a>
      <a href="/#manuel">Quién está detrás</a>
      <a class="foot-ig" href="https://www.instagram.com/orden.financiero/" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.6" fill="currentColor"/></svg>Instagram</a>
      <a class="foot-ig" href="https://www.linkedin.com/company/106909356/" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>LinkedIn</a>
      <a href="/privacidad">Privacidad</a>
    </nav>
    <span>© 2026 Orden Financiero · Programa de consultoría financiera para gastronomía</span>
  </div>
</footer>
</body>
</html>
"""


def migas(items):
    partes = [f'<a href="{p}">{html.escape(n)}</a>' if p else f'<span>{html.escape(n)}</span>' for n, p in items]
    return '  <nav class="migas" aria-label="Ruta">' + ' › '.join(partes) + '</nav>'


def breadcrumb_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, **({"item": BASE + p} if p else {})}
        for i, (n, p) in enumerate(items)]}


# Formación de Manuel: logos en /logos/formacion (caja del autor y alumniOf del JSON-LD)
FORMACION = [
    {"logo": "unlp.png", "ancho": 36, "alto": 17, "institucion": "Universidad Nacional de La Plata", "titulo": "Licenciatura en Administración", "web": "https://unlp.edu.ar"},
    {"logo": "ditella.svg", "ancho": 17, "alto": 17, "institucion": "Universidad Torcuato Di Tella", "titulo": "Gestión de restaurantes", "web": "https://www.utdt.edu"},
    {"logo": "iae.png", "ancho": 17, "alto": 17, "institucion": "IAE Business School", "titulo": "Presupuesto y tablero de control", "web": "https://www.iae.edu.ar"},
    {"logo": "coderhouse.svg", "ancho": 58, "alto": 7, "institucion": "Coderhouse", "titulo": "Análisis de datos", "web": "https://www.coderhouse.com"},
]
FORMACION_HTML = '<div class="formacion"><p class="formacion-titulo">Formación</p><ul>' + ''.join(
    f'<li><span class="logo"><img src="/logos/formacion/{f["logo"]}" alt="{f["institucion"]}" width="{f["ancho"]}" height="{f["alto"]}" loading="lazy"></span><span>{f["titulo"]}</span></li>'
    for f in FORMACION) + '</ul></div>'

# Calculadoras con dirección propia (30/11/2026). En Google, las búsquedas de "qué es" y "fórmula"
# las contesta el resumen de IA; lo que sigue recibiendo clics y enlaces son las herramientas.
# Cada una reusa la calculadora de su guía (CALCULADORAS) y los mismos números de ejemplo.
#   busqueda: la frase por la que tiene que aparecer; el build frena si no está en el title y el h1.
CALC_OUT = ROOT / 'calculadoras'
CALC_ACTUALIZADA = '2026-11-30'
PAGINAS_CALC = [
    {'slug': 'food-cost', 'clave': 'food-cost', 'guia': 'food-cost', 'nombre': 'Food cost',
     'busqueda': 'calculadora de food cost',
     'title': 'Calculadora de food cost de un plato, gratis',
     'h1': 'Calculadora de food cost',
     'description': 'Poné el costo y el precio de un plato y mirá su food cost al instante, con o sin IVA. Gratis y sin registrarte.',
     'formula': 'Food cost del plato % = Costo del plato / Precio sin IVA × 100',
     'faq': [
         ('¿Cómo se calcula el food cost de un plato?', 'Dividí lo que te cuesta hacer el plato por el precio sin IVA y multiplicá por 100. Una milanesa que cuesta $4.145 y se cobra $16.800 con IVA tiene un food cost de 29,9 %.'),
         ('¿Qué food cost es bueno?', 'En gastronomía se toma como referencia entre 25 % y 35 %. Más que la referencia, sirve fijar tu objetivo y mirar cómo se mueve mes a mes.')]},
    {'slug': 'merma', 'clave': 'costo-ingrediente', 'guia': 'merma', 'nombre': 'Merma',
     'busqueda': 'calculadora de merma',
     'title': 'Calculadora de merma y costo real de un ingrediente',
     'h1': 'Calculadora de merma',
     'description': 'Poné el precio por kilo y cuánto te queda limpio, y mirá lo que te cuesta de verdad ese ingrediente en cada plato. Gratis.',
     'formula': 'Costo real por kilo = Precio por kilo / Rendimiento\nCosto = Costo real por kilo / 1.000 × Gramos',
     'faq': [
         ('¿Cómo se calcula la merma de un ingrediente?', 'Pesá lo que comprás y lo que te queda limpio para usar. Si de 1 kilo de nalga te quedan 800 g, el rendimiento es 80 % y la merma, 20 %.'),
         ('¿Cómo cambia el costo con la merma?', 'El kilo limpio sale más caro que el kilo que pagás: precio por kilo ÷ rendimiento. La nalga a $12.000 el kilo, con 80 % de rendimiento, cuesta $15.000 el kilo limpio: 200 g en el plato son $3.000.')]},
    {'slug': 'punto-de-equilibrio', 'clave': 'punto-de-equilibrio', 'guia': 'punto-de-equilibrio', 'nombre': 'Punto de equilibrio',
     'busqueda': 'calculadora de punto de equilibrio',
     'title': 'Calculadora de punto de equilibrio para tu negocio',
     'h1': 'Calculadora de punto de equilibrio',
     'description': 'Poné tus gastos fijos y cuánto se te va en mercadería, y mirá cuánto tenés que vender por día y por mes para no perder plata.',
     'formula': 'Punto de equilibrio en pesos = Costos fijos / Margen de contribución %',
     'faq': [
         ('¿Cómo se calcula el punto de equilibrio?', 'Dividí los gastos fijos del mes por la parte de cada venta que te queda después de pagar la mercadería. Una panadería con $6.000.000 de gastos fijos, a la que la mercadería le lleva $60 de cada $100, tiene que vender $15.000.000 por mes: $600.000 por día si abre 25 días.'),
         ('¿El punto de equilibrio es mi meta de ventas?', 'No. Es el piso: vendiendo eso no ganás ni perdés. Tu ganancia y los impuestos van arriba de ese número.')]},
    {'slug': 'precio-de-venta', 'clave': 'precio', 'guia': 'precio-de-venta', 'nombre': 'Precio de venta',
     'busqueda': 'calculadora de precio de venta',
     'title': 'Calculadora de precio de venta de un plato o un producto',
     'h1': 'Calculadora de precio de venta',
     'description': 'Poné lo que te cuesta un plato o un producto y qué parte del precio querés que sea costo, y mirá el precio de carta con IVA.',
     'formula': 'Precio sin IVA = Costo / Parte del precio que querés que sea costo\nPrecio de carta = Precio sin IVA × 1,21',
     'faq': [
         ('¿Cómo se calcula el precio de venta de un plato?', 'Dividí el costo por la parte del precio que querés que sea costo. Un plato que cuesta $4.145, si querés que el costo sea $30 de cada $100, da $13.817 sin IVA: $16.718 de carta.'),
         ('¿Ese es el precio que tengo que cobrar?', 'Es el piso que marcan tus costos. El precio final lo decidís mirando también lo que cobra tu competencia y cómo querés que te vean.')]},
    {'slug': 'margen-de-ganancia', 'clave': 'margen', 'guia': 'margen-de-ganancia', 'nombre': 'Margen de ganancia',
     'busqueda': 'calculadora de margen de ganancia',
     'title': 'Calculadora de margen de ganancia y markup',
     'h1': 'Calculadora de margen de ganancia',
     'description': 'Poné el precio y el costo de un producto y mirá tu margen de ganancia, el markup y cuánto te queda por venta. Gratis.',
     'formula': 'Margen % = (Precio sin IVA − Costo) / Precio sin IVA × 100',
     'faq': [
         ('¿Cómo se calcula el margen de ganancia?', 'Restale el costo al precio sin IVA y dividí por el precio sin IVA. Un producto que vendés a $17.500 y te cuesta $10.500 deja $7.000: un margen de 40 %.'),
         ('¿Margen y markup son lo mismo?', 'No. El margen se calcula sobre el precio y el markup, sobre el costo. En el mismo ejemplo el margen es 40 % y el markup, 66,7 %.')]},
    {'slug': 'rentabilidad', 'clave': 'rentabilidad', 'guia': 'rentabilidad-de-un-negocio', 'nombre': 'Rentabilidad',
     'busqueda': 'calculadora de rentabilidad',
     'title': 'Calculadora de rentabilidad de un negocio',
     'h1': 'Calculadora de rentabilidad',
     'description': 'Poné lo que vendiste y lo que te quedó en el mes y mirá tu rentabilidad sobre ventas, sobre lo invertido y en cuánto recuperás la plata.',
     'formula': 'Rentabilidad sobre ventas % = Resultado neto / Ventas netas × 100\nRentabilidad sobre la inversión % = Resultado neto del año / Plata invertida × 100',
     'faq': [
         ('¿Cómo se calcula la rentabilidad de un negocio?', 'Sobre ventas: resultado neto ÷ ventas netas × 100. Sobre la inversión: resultado neto del año ÷ plata invertida × 100. Un restaurante que gana $4.547.500 por mes sobre $30.000.000 de ventas netas tiene 15,2 % sobre ventas; con $120.000.000 invertidos, 45,5 % por año.'),
         ('¿Tengo que incluir mi sueldo?', 'Sí. Si trabajás en el negocio, poné tu sueldo en los gastos antes de calcular. Si no, la rentabilidad sale inflada.')]},
    {'slug': 'aumento-de-precios', 'clave': 'actualizar', 'guia': 'actualizar-precios-por-inflacion', 'nombre': 'Aumento de precios',
     'busqueda': 'calculadora de aumento de precios',
     'title': 'Calculadora de aumento de precios por inflación',
     'h1': 'Calculadora de aumento de precios',
     'description': 'Poné cuánto te costaba antes, cuánto te cuesta hoy y a cuánto vendés, y mirá el precio nuevo para que te siga dejando lo mismo.',
     'formula': 'Precio nuevo = Precio actual × Costo de hoy / Costo anterior',
     'faq': [
         ('¿Cuánto tengo que subir un precio cuando aumenta el costo?', 'En la misma proporción en que subió el costo. Si la milanesa pasó de costarte $4.145 a $4.445, el precio de $16.800 pasa a $18.100, redondeado para arriba a los $100.'),
         ('¿Qué pasa si no subo el precio?', 'Cada venta te deja menos. En el ejemplo, $300 menos por cada milanesa.')]},
]
CALC_DE_GUIA = {c['guia']: c for c in PAGINAS_CALC}
# Una guía que usa la calculadora de otra (las de rubro) enlaza a esa misma página de calculadora.
CALC_DE_CLAVE = {c['clave']: c for c in PAGINAS_CALC}


def generar_calculadoras(por_slug, org):
    """Escribe /calculadoras y una página por calculadora. Devuelve las rutas para el sitemap."""
    CALC_OUT.mkdir(exist_ok=True)
    e = html.escape
    for c in PAGINAS_CALC:
        assert c['clave'] in CALCULADORAS and c['guia'] in por_slug, f"calculadora {c['slug']}: clave o guía desconocida"
        if len(c['title']) > MAX_TITULO or len(c['description']) > MAX_DESCRIPCION:
            raise SystemExit(f"La calculadora {c['slug']} tiene el title ({len(c['title'])}) o la description "
                             f"({len(c['description'])}) más largos de lo que Google muestra.")
        if _plano(c['busqueda']) not in _plano(c['title']) or _plano(c['busqueda']) not in _plano(c['h1']):
            raise SystemExit(f"La calculadora {c['slug']} no tiene \"{c['busqueda']}\" en el title y en el h1.")
    for c in PAGINAS_CALC:
        g = por_slug[c['guia']]
        path = '/calculadoras/' + c['slug']
        origen = 'calculadora-' + c['slug']
        items = [("Inicio", "/"), ("Calculadoras", "/calculadoras"), (c['nombre'], None)]
        otras = ''.join(f'<li><a href="/calculadoras/{x["slug"]}">{e(x["nombre"])}</a></li>' for x in PAGINAS_CALC if x is not c)
        faq_html = ''.join(
            f'    <details><summary><h3>{e(q)}</h3>{CHEVRON}</summary><div class="faq-r">\n    <p>{e(a)}</p>\n    </div></details>\n'
            for q, a in c['faq'])
        banda = cta_final(origen).replace('\n  ', '\n    ')
        cuerpo = f"""  <section class="guia-cab">
    {CIRCULOS}
{migas(items)}
    <p class="eyebrow">Calculadora · Gratis</p>
    <h1>{e(c['h1'])}</h1>
    <p class="bajada">{e(c['description'])}</p>
  </section>
  <div class="guia-cuerpo">
    <div class="guia-principal">
{calc_html_de(c['clave'], c['slug'], origen=origen)}      <article>
    <h2>Cómo se calcula</h2>
    {formula_html(c['formula'])}
    <p>El paso a paso, con ejemplo y cómo armarlo en Excel, está en la guía de <a href="/guias/{g['slug']}">{e(g['miga'].lower())}</a>.</p>
{banda}
    <h2>Preguntas frecuentes</h2>
    <div class="faq">
{faq_html}    </div>
      </article>
      <section class="seguir"><h2>Otras calculadoras</h2><ul class="lista-calc">{otras}</ul></section>
    </div>
    <nav class="indice-guia" aria-label="Otras calculadoras"><p>Otras calculadoras</p><ol>{otras}</ol></nav>
  </div>
{calc_js(c['clave'])}"""
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebApplication", "@id": BASE + path + "#app", "name": c['h1'], "url": BASE + path,
             "description": c['description'], "inLanguage": "es-AR", "applicationCategory": "FinanceApplication",
             "operatingSystem": "Cualquiera", "isAccessibleForFree": True,
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "ARS"}, "publisher": org,
             "isPartOf": {"@id": BASE + "/calculadoras#coleccion"}},
            breadcrumb_ld(items),
            {"@type": "FAQPage", "@id": BASE + path + "#faq", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c['faq']]}]}
        (CALC_OUT / f"{c['slug']}.html").write_text(pagina(
            title=c['title'], description=c['description'], path=path, og_type='website', ld=ld, cuerpo=cuerpo,
            cta_origen=origen, main_clase='guia', cta_abajo=False), encoding='utf-8', newline='\n')

    # Índice /calculadoras
    items = [("Inicio", "/"), ("Calculadoras", None)]
    desc = ('Calculadoras gratis para dueños de negocio gastronómico: food cost, merma, precio de venta, margen, '
            'punto de equilibrio y rentabilidad.')
    tarjetas = ''.join(
        f'      <li><a href="/calculadoras/{c["slug"]}"><strong>{e(c["h1"])}</strong>'
        f'<span class="desc">{e(c["description"])}</span></a></li>\n' for c in PAGINAS_CALC)
    cuerpo = f"""  <section class="portada">
    {CIRCULOS}
{migas(items)}
    <p class="eyebrow"><span class="punto" aria-hidden="true"></span>Calculadoras</p>
    <h1>Calculadoras gratis para <em>tu negocio gastronómico</em></h1>
    <p class="bajada">{desc}</p>
    <p class="cifras"><strong>{len(PAGINAS_CALC)} calculadoras</strong> · con números de ejemplo · tus números no se guardan ni se envían</p>
  </section>
  <section class="problema">
    <ul class="tarjetas">
{tarjetas}    </ul>
  </section>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": BASE + "/calculadoras#coleccion", "url": BASE + "/calculadoras",
         "name": "Calculadoras gratis para tu negocio gastronómico", "description": desc, "inLanguage": "es-AR",
         "isPartOf": {"@id": BASE + "/#website"}, "publisher": org,
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": BASE + "/calculadoras/" + c['slug'], "name": c['h1']}
             for i, c in enumerate(PAGINAS_CALC)]}},
        breadcrumb_ld(items)]}
    (CALC_OUT / 'index.html').write_text(pagina(
        title='Calculadoras gratis para tu negocio gastronómico', description=desc, path='/calculadoras',
        og_type='website', ld=ld, cuerpo=cuerpo, cta_origen='calculadoras', main_clase='ancho'), encoding='utf-8', newline='\n')
    return ['/calculadoras'] + ['/calculadoras/' + c['slug'] for c in PAGINAS_CALC]


MAX_MINUTOS = 15  # regla del dueño (16/09/2026): ninguna guía puede pasar de 15 min de lectura

# Lo que Google llega a mostrar antes de cortar con "…" (17/09/2026). El title
# apunta a 60; 65 es el techo, y solo se gasta cuando el título lleva las dos
# búsquedas de una guía unida ("un tema, una guía"). La description se lee
# también como bajada abajo del h1, así que corta corta sirve dos veces.
MAX_TITULO = 65
MAX_DESCRIPCION = 160


def _plano(t):
    """Minúsculas y sin acentos, para comparar frases de búsqueda."""
    t = unicodedata.normalize('NFD', html.unescape(re.sub(r'<[^>]+>', ' ', t)).lower())
    return re.sub(r'\s+', ' ', ''.join(c for c in t if unicodedata.category(c) != 'Mn'))


def busquedas_sin_cubrir(g):
    """Control del 30/11/2026: cada búsqueda declarada en "busquedas" del META tiene que
    estar donde Google la pesa y el lector la ve: en el title o el h1, en un subtítulo
    (h2/h3) y en una pregunta frecuente. La guía de rentabilidad aparecía por
    "rentabilidad sobre ventas" en el puesto 26 sin tener la frase en ninguno de los tres."""
    faltan = []
    subtitulos = _plano(' | '.join(re.findall(r'<h[23][^>]*>(.*?)</h[23]>', g['cuerpo'], flags=re.S)))
    preguntas = _plano(' | '.join(x['q'] for x in g.get('faq', [])))
    cabeza = _plano(g['title'] + ' | ' + g['h1'])
    for b in g.get('busquedas', []):
        f = _plano(b)
        for nombre, donde in (('el title o el h1', cabeza), ('un subtítulo', subtitulos), ('una pregunta frecuente', preguntas)):
            if f not in donde:
                faltan.append(f'"{b}" no está en {nombre}')
    return faltan


def main():
    guias = leer_guias()
    for g in guias:
        n = minutos(g)
        if n > MAX_MINUTOS:
            raise SystemExit(f"La guía {g['slug']} marca {n} min: el máximo es {MAX_MINUTOS}. Recortala antes de generar.")
        if len(g['title']) > MAX_TITULO:
            raise SystemExit(f"El title de {g['slug']} tiene {len(g['title'])} caracteres: el máximo es "
                             f"{MAX_TITULO}. Google se lo corta. Recortalo antes de generar.")
        if len(g['description']) > MAX_DESCRIPCION:
            raise SystemExit(f"La description de {g['slug']} tiene {len(g['description'])} caracteres: el máximo "
                             f"es {MAX_DESCRIPCION}. Google se la corta. Recortala antes de generar.")
        faltan = busquedas_sin_cubrir(g)
        if faltan:
            raise SystemExit(f"La guía {g['slug']} no cubre sus búsquedas: " + '; '.join(faltan) + '.')
    OUT.mkdir(exist_ok=True)
    org = {"@id": BASE + "/#organization"}
    autor = {"@type": "Person", "@id": BASE + "/#manuel", "name": "Manuel Alfano", "url": BASE + "/#manuel",
             "alumniOf": [{"@type": "EducationalOrganization", "name": f["institucion"], "url": f["web"]} for f in FORMACION]}

    por_slug = {g['slug']: g for g in guias}
    grupos, problema_de = grupos_con(guias)
    OG_DIR.mkdir(exist_ok=True)
    for g in guias:
        (OG_DIR / f"{g['slug']}.html").write_text(plantilla_og(g, problema_de[g['slug']]), encoding='utf-8', newline='\n')
        path = '/guias/' + g['slug']
        items = [("Inicio", "/"), ("Guías", "/guias"), (g['miga'], None)]
        rel = [por_slug[x] for x in g.get('relacionadas', []) if x in por_slug]
        rel_html = ''
        if rel:
            rel_html = ('\n      <section class="seguir"><h2>Seguí leyendo</h2><ul class="tarjetas">\n'
                        + ''.join(tarjeta(x, problema_de[x['slug']]) for x in rel) + '      </ul></section>')
        faq = g.get('faq', [])
        faq_html = ''
        if faq:
            # "formula" opcional: se dibuja debajo de la respuesta; el JSON-LD usa solo el texto.
            # Desplegables (21/09/2026, pedido de Manu): la pregunta con una flecha y la respuesta
            # adentro. Google lee igual la respuesta cerrada, y el FAQPage del JSON-LD no cambia.
            faq_html = '\n    <h2>Preguntas frecuentes</h2>\n    <div class="faq">\n' + ''.join(
                f'    <details><summary><h3>{html.escape(x["q"])}</h3>{CHEVRON}</summary><div class="faq-r">\n'
                f'    <p>{html.escape(x["a"])}</p>\n'
                + (f'    {formula_html(x["formula"])}\n' if x.get('formula') else '') + '    </div></details>\n' for x in faq) + '    </div>\n'
        cd = CALC_DE_GUIA.get(g['slug']) or CALC_DE_CLAVE.get(g.get('calculadora'))
        if cd:
            rel_html += (f'\n      <p class="calc-aparte">¿Solo querés la cuenta? <a href="/calculadoras/{cd["slug"]}">'
                         f'{html.escape(cd["h1"])}</a> · <a href="/calculadoras">todas las calculadoras</a></p>')
        cuerpo_guia, descarga_js = con_descarga(g)
        # La banda del diagnóstico va antes de las preguntas frecuentes (o al final del artículo si no hay).
        banda = '\n' + cta_final('guia-' + g['slug'], g.get('cta_general', False)).replace('\n  ', '\n    ')
        cuerpo_art, toc = con_ids(cuerpo_guia + banda + faq_html)
        toc_html = ''.join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in toc)
        resumen = ''.join(f'<li>{html.escape(x)}</li>' for x in g.get('resumen', []))
        assert resumen, f"{g['slug']}: falta el resumen"
        calc_html, calc_js_g = '', ''
        if g.get('calculadora'):
            assert g['calculadora'] in CALCULADORAS, f"{g['slug']}: calculadora desconocida {g['calculadora']}"
            calc_html, calc_js_g = calc_html_de(g['calculadora'], g['slug']), calc_js(g['calculadora'])
        cuerpo = f"""  <section class="guia-cab">
    {CIRCULOS}
{migas(items)}
    <p class="eyebrow">Guía · {html.escape(problema_de[g['slug']]['corto'])}</p>
    <h1>{html.escape(g['h1'])}</h1>
    <p class="bajada">{html.escape(g['description'])}</p>
    <p class="autor">Por <a href="/#manuel">Manuel Alfano</a>, fundador de Orden Financiero · <span class="min">{minutos(g)} min de lectura</span> · Actualizada el {fecha_larga(g['actualizada'])}</p>
  </section>
  <div class="guia-cuerpo">
    <div class="guia-principal">
      <aside class="resumen"><p>Lo más importante</p><ul>{resumen}</ul></aside>
{calc_html}      <details class="indice-movil"><summary>En esta guía</summary><ol>{toc_html}</ol></details>
      <article>
{cuerpo_art}
      </article>
      <aside class="caja-autor"><img src="/foto-manuel-cutout.webp" alt="Manuel Alfano" width="72" height="72" loading="lazy"><div><strong>Manuel Alfano</strong><p>Fundador de Orden Financiero. Licenciado en Administración (UNLP) y más de 12 años en la gastronomía con negocio propio; hoy trabaja mano a mano con dueños de negocios gastronómicos para hacerlos más rentables.</p>{FORMACION_HTML}</div></aside>{rel_html}
    </div>
    <nav class="indice-guia" aria-label="En esta guía"><p>En esta guía</p><ol>{toc_html}</ol></nav>
  </div>
{SCROLLSPY}{descarga_js}{calc_js_g}"""
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "Article", "@id": BASE + path + "#article", "headline": g['h1'], "description": g['description'],
             "image": BASE + f"/guias/og/{g['slug']}.png", "inLanguage": "es-AR", "datePublished": g['publicada'],
             "dateModified": g['actualizada'], "author": autor, "publisher": org,
             "mainEntityOfPage": BASE + path, "isPartOf": {"@id": BASE + "/guias#coleccion"}},
            breadcrumb_ld(items)]}
        if faq:
            ld['@graph'].append({"@type": "FAQPage", "@id": BASE + path + "#faq", "mainEntity": [
                {"@type": "Question", "name": x['q'], "acceptedAnswer": {"@type": "Answer", "text": x['a']}} for x in faq]})
        # El title va sin "· Orden Financiero" (17/09): el sufijo se comia 19 de
        # los ~60 caracteres que Google muestra y le cortaba la cola al titulo.
        # La marca igual aparece en el resultado por og:site_name y el WebSite.
        (OUT / f"{g['slug']}.html").write_text(pagina(
            title=g['title'], description=g['description'], path=path,
            og_type='article', ld=ld, cuerpo=cuerpo, cta_origen='guia-' + g['slug'], main_clase='guia',
            og_image=f"/guias/og/{g['slug']}.png", view_content=VIEW_CONTENT.get(g['slug']),
            cta_abajo=False, barra=barra_html(g['slug'])), encoding='utf-8', newline='\n')

    # Indice /guias
    items = [("Inicio", "/"), ("Guías", None)]
    # 16/09/2026, pedido del dueño: el público es el dueño de negocio gastronómico
    desc = ('Guías prácticas para dueños de negocio gastronómico: precios, costos, márgenes y rentabilidad, '
            'con fórmulas y ejemplos en pesos.')
    # Agrupadas por el problema que resuelven (PROBLEMAS), en el orden en que le pasan al dueño.
    visibles = [(i + 1, p, lista) for i, (p, lista) in enumerate(grupos) if lista]
    # Atajos del panel derecho de la portada: la frase completa del problema y una flecha.
    atajos = ''.join(
        f'<a href="#{p["id"]}"><span class="n-mini" aria-hidden="true">{n}</span>'
        f'<span class="atajo-txt">{html.escape(p["titulo"])}</span><span class="flecha" aria-hidden="true">→</span></a>'
        for n, p, _ in visibles)
    secciones = ''
    for n, p, lista in visibles:
        secciones += (f'  <section class="problema" id="{p["id"]}" aria-labelledby="{p["id"]}-t">\n'
                      f'    <div class="problema-cab"><span class="problema-num" aria-hidden="true">{n}</span>'
                      f'<div><h2 id="{p["id"]}-t">{html.escape(p["titulo"])}</h2><p>{html.escape(p["linea"])}</p></div></div>\n'
                      '    <ul class="tarjetas">\n'
                      + ''.join(tarjeta(g, p) for g in lista)
                      + '    </ul>\n  </section>\n')
    guias = [g for _, _, lista in visibles for g in lista]

    cuerpo = f"""  <section class="portada">
    {CIRCULOS}
{migas(items)}
    <div class="portada-grid">
      <div class="portada-texto">
        <p class="eyebrow"><span class="punto" aria-hidden="true"></span>Guías</p>
        <h1>Guías de finanzas para <em>dueños de negocio gastronómico</em></h1>
        <p class="bajada">{desc}</p>
        <p class="cifras"><strong>{len(guias)} guías</strong> · fórmula, ejemplo en pesos y cómo armarlo en Excel en cada una</p>
        <p class="autor">Escritas por <a href="/#manuel">Manuel Alfano</a>, con más de 12 años en la gastronomía con negocio propio.</p>
      </div>
      <div class="portada-panel">
        <p class="atajos-t" id="atajos-t">¿Qué te pasa con los números?</p>
        <nav class="atajos" aria-labelledby="atajos-t">{atajos}</nav>
        <div class="buscador"><label for="buscar-guia">O buscá una guía</label><input id="buscar-guia" type="search" placeholder="Ej.: merma, IVA, precio" autocomplete="off"></div>
      </div>
    </div>
  </section>
  <p class="sin-resultados" id="sin-resultados" hidden>No encontramos guías con esa palabra. Probá con otra, o <a href="/?origen=guias-busqueda#diagnostico">hacé el diagnóstico</a> y te decimos por dónde empezar.</p>
{secciones}  <section class="problema" id="calculadoras" aria-labelledby="calculadoras-t">
    <div class="problema-cab"><div><h2 id="calculadoras-t">Calculadoras</h2><p>La cuenta sola, con tus números.</p></div></div>
    <ul class="lista-calc">{''.join(f'<li><a href="/calculadoras/{c["slug"]}">{html.escape(c["nombre"])}</a></li>' for c in PAGINAS_CALC)}</ul>
  </section>
  <script>
  (function () {{
    var campo = document.getElementById('buscar-guia');
    if (!campo) return;
    var norm = function (t) {{ return t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, ''); }};
    var tarjetas = [].slice.call(document.querySelectorAll('.problema .tarjetas li'));
    tarjetas.forEach(function (li) {{ li._texto = norm(li.textContent + ' ' + (li.getAttribute('data-claves') || '')); }});
    var grupos = [].slice.call(document.querySelectorAll('.problema'));
    var nada = document.getElementById('sin-resultados');
    var espera;
    campo.addEventListener('input', function () {{
      var q = norm(campo.value.trim());
      var total = 0;
      tarjetas.forEach(function (li) {{ var ok = !q || li._texto.indexOf(q) > -1; li.hidden = !ok; if (ok) total++; }});
      grupos.forEach(function (t) {{ t.hidden = !t.querySelector('.tarjetas li:not([hidden])'); }});
      nada.hidden = !(q && total === 0);
      clearTimeout(espera);
      if (q && window.gtag) espera = setTimeout(function () {{ gtag('event', 'guias_busqueda', {{ termino: q.slice(0, 40), resultados: total }}); }}, 900);
    }});
  }})();
  </script>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": BASE + "/guias#coleccion", "url": BASE + "/guias",
         "name": "Guías de finanzas para dueños de negocio gastronómico", "description": desc, "inLanguage": "es-AR",
         "isPartOf": {"@id": BASE + "/#website"}, "publisher": org,
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": BASE + "/guias/" + g['slug'], "name": g['h1']}
             for i, g in enumerate(guias)]}},
        breadcrumb_ld(items)]}
    (OUT / 'index.html').write_text(pagina(
        title='Guías de finanzas para dueños de negocio gastronómico', description=desc, path='/guias',
        og_type='website', ld=ld, cuerpo=cuerpo, cta_origen='guias', main_clase='ancho'), encoding='utf-8', newline='\n')

    # sitemap.xml completo
    ultima = max(g['actualizada'] for g in guias)
    urls = [('/', HOME_LASTMOD, 'monthly', '1.0'), ('/guias', ultima, 'weekly', '0.8')]
    urls += [('/guias/' + g['slug'], g['actualizada'], 'monthly', '0.7') for g in guias]
    urls += [(r, CALC_ACTUALIZADA, 'monthly', '0.8' if r == '/calculadoras' else '0.7') for r in generar_calculadoras(por_slug, org)]
    urls += [('/privacidad', '2026-09-14', 'yearly', '0.2')]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, lm, cf, pr in urls:
        xml += ['  <url>', f'    <loc>{BASE}{p}</loc>', f'    <lastmod>{lm}</lastmod>',
                f'    <changefreq>{cf}</changefreq>', f'    <priority>{pr}</priority>', '  </url>']
    xml.append('</urlset>')
    (ROOT / 'sitemap.xml').write_text('\n'.join(xml) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(guias)} guias, {len(PAGINAS_CALC)} calculadoras, indices y sitemap ({len(urls)} URLs)')


# Fecha del ultimo cambio de index.html que importa a Google (head o contenido).
HOME_LASTMOD = '2026-09-14'

if __name__ == '__main__':
    main()
