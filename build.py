#!/usr/bin/env python3
"""Genera el sitio karlkrispin.com en _site/ a partir de data/*.yml y textos/.

Uso:  python3 build.py            (requiere: pip install pyyaml)
GitHub Actions lo ejecuta solo en cada cambio (ver .github/workflows/pages.yml).
"""
import html
import os
import re
import shutil
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).parent
SALIDA = RAIZ / "_site"
LANGS = ["es", "en", "de"]


def cargar(nombre):
    with open(RAIZ / "data" / f"{nombre}.yml", encoding="utf-8") as f:
        return yaml.safe_load(f)


SITIO = cargar("sitio")
AUTOR = cargar("autor")
LIBROS = cargar("libros") or []
ARTICULOS = cargar("articulos") or []
PRENSA = cargar("prensa") or []
FOTOS = cargar("fotos") or []
T = SITIO["t"]
PAG = SITIO["paginas"]
DOM = SITIO["dominio"].rstrip("/")

e = lambda s: html.escape(str(s or ""), quote=True)


def tr(campo, lang):
    """Devuelve el texto en el idioma pedido (o en español si falta)."""
    if isinstance(campo, dict):
        return campo.get(lang) or campo.get("es") or ""
    return campo or ""


def url(pagina, lang, extra=""):
    raiz = SITIO["idiomas"][lang]["raiz"]
    ruta = PAG[pagina][lang][0]
    partes = [p for p in (raiz, ruta, extra) if p]
    return "/" + "/".join(partes) + ("/" if partes else "")


MESES = {
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
    "en": "January February March April May June July August September October November December",
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
}


def fecha(f, lang):
    if not f:
        return tr(T["sin_fecha"], lang)
    if isinstance(f, str):
        f = date.fromisoformat(f)
    m = MESES[lang].split()[f.month - 1]
    if lang == "es":
        return f"{f.day} de {m} de {f.year}"
    if lang == "de":
        return f"{f.day}. {m} {f.year}"
    return f"{m} {f.day}, {f.year}"


def clave_fecha(x):
    f = x.get("fecha")
    if isinstance(f, str):
        f = date.fromisoformat(f)
    return f or date(1900, 1, 1)


# ---------- Markdown mínimo para los textos completos ----------
def md(texto):
    def inline(s):
        s = e(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
        s = re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
        return s

    out = []
    for bloque in re.split(r"\n\s*\n", texto.strip()):
        b = bloque.strip()
        if b.startswith("## "):
            out.append(f"<h2>{inline(b[3:])}</h2>")
        elif b.startswith("### "):
            out.append(f"<h3>{inline(b[4:])}</h3>")
        elif b.startswith(">"):
            lineas = " ".join(l.lstrip("> ").strip() for l in b.splitlines())
            out.append(f"<blockquote><p>{inline(lineas)}</p></blockquote>")
        elif b in ("***", "---", "* * *"):
            out.append('<p class="asterismo">⁂</p>')
        else:
            out.append(f"<p>{inline(' '.join(b.splitlines()))}</p>")
    return "\n".join(out)


def leer_textos():
    """textos/<slug>/<idioma>.md con cabecera YAML entre ---."""
    res = {}
    carpeta = RAIZ / "textos"
    for d in sorted(carpeta.iterdir()) if carpeta.exists() else []:
        if not d.is_dir() or d.name.startswith("_"):
            continue
        for lang in LANGS:
            p = d / f"{lang}.md"
            if p.exists():
                crudo = p.read_text(encoding="utf-8")
                m = re.match(r"^---\n(.*?)\n---\n(.*)$", crudo, re.S)
                meta, cuerpo = (yaml.safe_load(m.group(1)), m.group(2)) if m else ({}, crudo)
                res.setdefault(d.name, {})[lang] = {"meta": meta or {}, "html": md(cuerpo)}
    return res


TEXTOS = leer_textos()
# Los artículos que tienen texto completo en el sitio
for a in ARTICULOS:
    if a.get("texto") and a["texto"] not in TEXTOS:
        print(f"AVISO: el artículo «{a['titulo']['es']}» apunta a textos/{a['texto']}/ pero esa carpeta no existe.")

FOTO_PRINCIPAL = next((f for f in FOTOS if f.get("publicar") and f.get("archivo") and f.get("principal")), None) \
    or next((f for f in FOTOS if f.get("publicar") and f.get("archivo")), None)


# ---------- Plantilla común ----------
def pagina(lang, clave, titulo, cuerpo, equivalentes=None, descripcion=None, clase=""):
    equivalentes = equivalentes or {l: url(clave, l) for l in LANGS}
    nombre = AUTOR["nombre"]
    titulo_full = nombre if clave == "inicio" else f"{titulo} · {nombre}"
    desc = descripcion or tr(T["descripcion"], lang)
    nav = "".join(
        f'<li><a href="{url(k, lang)}"{" aria-current=\"page\"" if k == clave else ""}>{e(PAG[k][lang][1])}</a></li>'
        for k in PAG if k != "inicio"
    )
    idiomas = "".join(
        f'<li><a href="{equivalentes[l]}" hreflang="{l}" lang="{l}" title="{e(SITIO["idiomas"][l]["nombre"])}"'
        f'{" aria-current=\"true\"" if l == lang else ""}>{SITIO["idiomas"][l]["corto"]}</a></li>'
        for l in LANGS
    )
    alternos = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOM}{equivalentes[l]}">' for l in LANGS)
    alternos += f'<link rel="alternate" hreflang="x-default" href="{DOM}{equivalentes["es"]}">'
    imagen_og = f'{DOM}/img/fotos/{FOTO_PRINCIPAL["archivo"]}' if FOTO_PRINCIPAL else f"{DOM}/img/og.png"
    redes = " · ".join(f'<a href="{e(r["url"])}" rel="me noopener">{e(r["nombre"])}</a>' for r in AUTOR["redes"])
    anio = date.today().year
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo_full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{DOM}{equivalentes[lang]}">
{alternos}
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titulo_full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{DOM}{equivalentes[lang]}">
<meta property="og:image" content="{imagen_og}">
<meta property="og:locale" content="{ {'es': 'es_VE', 'en': 'en_US', 'de': 'de_DE'}[lang] }">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/estilo.css">
<!-- Estadísticas de visitas (GoatCounter: sin cookies, sin datos personales) -->
<script data-goatcounter="https://karlkrispin.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</head>
<body class="{clase}">
<a class="saltar" href="#contenido">↓</a>
<header class="cabecera">
  <div class="cabecera__in">
    <a class="marca" href="{url('inicio', lang)}">Karl Krispin</a>
    <button class="menu-btn" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span></span><span></span></button>
    <nav id="menu" class="menu" aria-label="Menu">
      <ul class="menu__secciones">{nav}</ul>
      <ul class="menu__idiomas">{idiomas}</ul>
    </nav>
  </div>
</header>
<main id="contenido">
{cuerpo}
</main>
<footer class="pie">
  <div class="pie__in">
    <p class="pie__marca">Karl Krispin</p>
    <p class="pie__redes">{redes}</p>
    <p class="pie__legal">© {anio} Karl Krispin. {e(tr(T['derechos'], lang))}<br>{e(tr(T['credito_web'], lang))} <a href="https://casacapriles.com" rel="noopener">Casa Capriles</a></p>
  </div>
</footer>
<script src="/js/sitio.js" defer></script>
</body>
</html>
"""


def encabezado(titulo, entradilla=""):
    ent = f'<p class="entradilla">{e(entradilla)}</p>' if entradilla else ""
    return f'<header class="titular"><h1>{e(titulo)}</h1>{ent}</header>'


def retrato(lang, clase="retrato"):
    if FOTO_PRINCIPAL:
        f = FOTO_PRINCIPAL
        return (f'<figure class="{clase}"><img src="/img/fotos/{e(f["archivo"])}" alt="{e(tr(f["pie"], lang))}">'
                f'<figcaption>{e(tr(f["pie"], lang))} · {e(f["credito"])}</figcaption></figure>')
    return (f'<figure class="{clase} retrato--vacio" aria-label="{e(tr(T["foto_pendiente"], lang))}">'
            f'<div class="monograma"><span>K</span><span>K</span></div>'
            f'<figcaption>{e(tr(T["foto_pendiente"], lang))}</figcaption></figure>')


def portada(libro):
    if libro.get("portada"):
        return f'<img class="libro__img" src="/img/portadas/{e(libro["portada"])}" alt="{e(libro["titulo"])}" loading="lazy">'
    return (f'<div class="libro__tapa tapa--{e(libro["genero"])}"><span class="tapa__autor">Karl Krispin</span>'
            f'<span class="tapa__titulo">{e(libro["titulo"])}</span><span class="tapa__sello">{e(libro.get("editorial"))}</span></div>')


def ficha_libro(libro, lang, completa=True):
    genero = tr(SITIO["generos"][libro["genero"]], lang)
    sinopsis = tr(libro.get("sinopsis"), lang)
    nota = tr(libro.get("nota"), lang)
    extra = ""
    if completa:
        if sinopsis:
            extra += f'<p class="libro__sinopsis">{e(sinopsis)}</p>'
        if nota:
            extra += f'<p class="libro__nota">{e(nota)}</p>'
        if libro.get("enlace"):
            extra += f'<p><a class="enlace" href="{e(libro["enlace"])}">{e(tr(T["leer_original"], lang))} →</a></p>'
    return (f'<article class="libro" data-genero="{e(libro["genero"])}" id="{e(libro["slug"])}">{portada(libro)}'
            f'<div class="libro__datos"><p class="etiqueta">{e(genero)} · {libro["anio"]}</p>'
            f'<h3 class="libro__titulo">{e(libro["titulo"])}</h3>'
            f'<p class="libro__sello">{e(libro.get("editorial"))}</p>{extra}</div></article>')


def fila_articulo(a, lang):
    titulo = tr(a["titulo"], lang)
    original = a["titulo"]["es"]
    sub = f'<span class="original" lang="es">{e(original)}</span>' if lang != "es" and titulo != original else ""
    acciones = []
    slug = a.get("texto")
    if slug and slug in TEXTOS and lang in TEXTOS[slug]:
        acciones.append(f'<a class="enlace" href="{url("textos", lang, slug)}">{e(tr(T["leer_aqui"], lang))}</a>')
    nota_es = tr(T["original_es"], lang)
    acciones.append(f'<a class="enlace enlace--ext" href="{e(a["url"])}" rel="noopener">{e(tr(T["leer_original"], lang))}'
                    f'{" (" + e(nota_es) + ")" if nota_es else ""} ↗</a>')
    return (f'<li class="texto" data-medio="{e(a["medio"])}"><p class="etiqueta">{e(a["medio"])} · {fecha(a.get("fecha"), lang)}</p>'
            f'<h3 class="texto__titulo">{e(titulo)}</h3>{sub}<p class="texto__acciones">{" · ".join(acciones)}</p></li>')


# ---------- Páginas ----------
def p_inicio(lang):
    destacados = [l for l in LIBROS if l.get("destacado")][:4]
    libros = "".join(ficha_libro(l, lang, completa=False) for l in destacados)
    recientes = sorted(ARTICULOS, key=clave_fecha, reverse=True)[:6]
    textos = "".join(fila_articulo(a, lang) for a in recientes)
    cita = AUTOR.get("cita")
    bloque_cita = ""
    if cita:
        bloque_cita = (f'<section class="cita"><blockquote><p>{e(tr(cita["texto"], lang))}</p>'
                       f'<footer>{e(cita["fuente"])}</footer></blockquote></section>')
    cuerpo = f"""
<section class="portada">
  <div class="portada__texto">
    <p class="etiqueta">{e(tr(AUTOR['lema'], lang))}</p>
    <h1 class="portada__nombre">Karl<br>Krispin</h1>
    <p class="portada__intro">{e(tr(AUTOR['presentacion'], lang))}</p>
    <p><a class="boton" href="{url('biografia', lang)}">{e(tr(T['leer_bio'], lang))}</a></p>
  </div>
  {retrato(lang, 'retrato retrato--portada')}
</section>
{bloque_cita}
<section class="seccion">
  <div class="seccion__cab"><h2>{e(tr(T['obra_reciente'], lang))}</h2><a class="enlace" href="{url('obra', lang)}">{e(tr(T['ver_toda_obra'], lang))} →</a></div>
  <div class="libros libros--destacados">{libros}</div>
</section>
<section class="seccion">
  <div class="seccion__cab"><h2>{e(tr(T['ultimos_textos'], lang))}</h2><a class="enlace" href="{url('textos', lang)}">{e(tr(T['ver_textos'], lang))} →</a></div>
  <ul class="textos textos--columnas">{textos}</ul>
</section>
"""
    return pagina(lang, "inicio", "", cuerpo, clase="es-inicio")


def p_biografia(lang):
    parrafos = "".join(f"<p>{e(p)}</p>" for p in AUTOR["biografia"][lang])
    crono = "".join(f'<li><span class="crono__anio">{c["anio"]}</span><span>{e(tr(c, lang))}</span></li>'
                    for c in AUTOR["cronologia"])
    cuerpo = f"""
{encabezado(PAG['biografia'][lang][1], tr(AUTOR['lema'], lang))}
<div class="bio">
  <div class="bio__texto prosa">{parrafos}</div>
  <aside class="bio__lateral">{retrato(lang)}
    <h2 class="pequeño">{e(tr(T['cronologia'], lang))}</h2><ol class="crono">{crono}</ol>
  </aside>
</div>"""
    return pagina(lang, "biografia", PAG["biografia"][lang][1], cuerpo)


def p_obra(lang):
    orden = list(SITIO["generos"].keys())
    presentes = [g for g in orden if any(l["genero"] == g for l in LIBROS)]
    filtros = f'<button class="filtro" aria-pressed="true" data-filtro="*">{e(tr(T["todos"], lang))}</button>' + "".join(
        f'<button class="filtro" aria-pressed="false" data-filtro="{g}">{e(tr(SITIO["generos"][g], lang))}</button>' for g in presentes)
    libros = sorted(LIBROS, key=lambda l: -int(l["anio"]))
    fichas = "".join(ficha_libro(l, lang) for l in libros)
    cuerpo = f"""
{encabezado(PAG['obra'][lang][1])}
<div class="filtros" data-grupo="libros" role="toolbar">{filtros}</div>
<div class="libros libros--lista" data-filtrable="genero">{fichas}</div>"""
    return pagina(lang, "obra", PAG["obra"][lang][1], cuerpo)


def p_textos(lang):
    medios = []
    for a in ARTICULOS:
        if a["medio"] not in medios:
            medios.append(a["medio"])
    filtros = f'<button class="filtro" aria-pressed="true" data-filtro="*">{e(tr(T["todos"], lang))}</button>' + "".join(
        f'<button class="filtro" aria-pressed="false" data-filtro="{e(m)}">{e(m)}</button>' for m in medios)
    filas = "".join(fila_articulo(a, lang) for a in sorted(ARTICULOS, key=clave_fecha, reverse=True))
    cuerpo = f"""
{encabezado(PAG['textos'][lang][1], tr(T['aviso_textos'], lang))}
<div class="filtros" role="toolbar">{filtros}</div>
<ul class="textos" data-filtrable="medio">{filas}</ul>"""
    return pagina(lang, "textos", PAG["textos"][lang][1], cuerpo)


def p_texto(slug, lang, datos):
    m = datos["meta"]
    equivalentes = {l: (url("textos", l, slug) if l in TEXTOS[slug] else url("textos", l)) for l in LANGS}
    linea = " · ".join(x for x in [e(m.get("medio")), fecha(m.get("fecha"), lang) if m.get("fecha") else ""] if x)
    trad = ""
    if m.get("traduccion"):
        trad = f'<p class="etiqueta">{e(tr(T["traducido"], lang))}: {e(m["traduccion"])}</p>'
    fuente = f'<p><a class="enlace" href="{e(m["url"])}">{e(tr(T["leer_original"], lang))} ↗</a></p>' if m.get("url") else ""
    cuerpo = f"""
<article class="articulo">
  <header class="titular titular--texto"><p class="etiqueta">{linea}</p><h1>{e(m.get('titulo', slug))}</h1>{trad}</header>
  <div class="prosa prosa--lectura">{datos['html']}</div>
  <footer class="articulo__pie">{fuente}<p><a class="enlace" href="{url('textos', lang)}">← {e(tr(T['volver'], lang))}</a></p></footer>
</article>"""
    return pagina(lang, "textos", m.get("titulo", slug), cuerpo, equivalentes=equivalentes)


def p_prensa(lang):
    filas = []
    for p in sorted(PRENSA, key=clave_fecha, reverse=True):
        tipo = tr(SITIO["tipos_prensa"].get(p["tipo"], {}), lang)
        autor = f' <span class="por">{e(tr(T["por"], lang))} {e(p["autor"])}</span>' if p.get("autor") else ""
        resumen = f'<p class="texto__resumen">{e(tr(p.get("resumen"), lang))}</p>' if p.get("resumen") else ""
        filas.append(f'<li class="texto"><p class="etiqueta">{e(tipo)} · {e(p["medio"])} · {fecha(p.get("fecha"), lang)}</p>'
                     f'<h3 class="texto__titulo"><a href="{e(p["url"])}" rel="noopener" lang="es">{e(p["titulo"])}</a>{autor}</h3>{resumen}</li>')
    cuerpo = f"""
{encabezado(PAG['prensa'][lang][1], tr(T['aviso_prensa'], lang))}
<ul class="textos">{''.join(filas)}</ul>"""
    return pagina(lang, "prensa", PAG["prensa"][lang][1], cuerpo)


def p_galeria(lang):
    pub = [f for f in FOTOS if f.get("publicar") and f.get("archivo")]
    if pub:
        items = "".join(
            f'<figure class="foto"><img src="/img/fotos/{e(f["archivo"])}" alt="{e(tr(f["pie"], lang))}" loading="lazy">'
            f'<figcaption>{e(tr(f["pie"], lang))}<span class="credito">© {e(f["credito"])}</span></figcaption></figure>'
            for f in pub)
        contenido = f'<div class="galeria">{items}</div>'
    else:
        contenido = f'<div class="galeria galeria--vacia">{retrato(lang)}</div>'
    cuerpo = f"""
{encabezado(PAG['galeria'][lang][1], tr(T['aviso_galeria'], lang))}
{contenido}"""
    return pagina(lang, "galeria", PAG["galeria"][lang][1], cuerpo)


def p_contacto(lang):
    c = AUTOR.get("contacto") or {}
    filas = []
    if c.get("email"):
        filas.append(f'<p class="contacto__mail"><a href="mailto:{e(c["email"])}">{e(c["email"])}</a></p>')
    if c.get("editorial"):
        filas.append(f'<p><span class="etiqueta">{e(tr(T["editorial"], lang))}</span><br>{e(c["editorial"])}</p>')
    redes = "".join(f'<li><a href="{e(r["url"])}" rel="me noopener">{e(r["nombre"])}</a></li>' for r in AUTOR["redes"])
    filas.append(f'<p class="etiqueta">{e(tr(T["redes"], lang))}</p><ul class="redes">{redes}</ul>')
    cuerpo = f"""
{encabezado(PAG['contacto'][lang][1], tr(T['aviso_contacto'], lang))}
<div class="contacto">{''.join(filas)}</div>"""
    return pagina(lang, "contacto", PAG["contacto"][lang][1], cuerpo)


# ---------- Escritura ----------
def escribir(ruta_url, contenido):
    destino = SALIDA / ruta_url.strip("/") / "index.html" if ruta_url.strip("/") else SALIDA / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(contenido, encoding="utf-8")


def main():
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    shutil.copytree(RAIZ / "static", SALIDA)
    urls = []
    gen = {"inicio": p_inicio, "biografia": p_biografia, "obra": p_obra, "textos": p_textos,
           "prensa": p_prensa, "galeria": p_galeria, "contacto": p_contacto}
    for lang in LANGS:
        for clave, f in gen.items():
            escribir(url(clave, lang), f(lang))
            urls.append(url(clave, lang))
        for slug, versiones in TEXTOS.items():
            if lang in versiones:
                u = url("textos", lang, slug)
                escribir(u, p_texto(slug, lang, versiones[lang]))
                urls.append(u)
    # 404
    (SALIDA / "404.html").write_text(pagina("es", "inicio", "404", encabezado(
        "Página no encontrada · Page not found · Seite nicht gefunden") +
        '<p class="centro"><a class="boton" href="/">Karl Krispin</a></p>'), encoding="utf-8")
    hoy = date.today().isoformat()
    (SALIDA / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{hoy}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (SALIDA / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOM}/sitemap.xml\n", encoding="utf-8")
    (SALIDA / ".nojekyll").write_text("")
    print(f"Listo: {len(urls)} páginas en {SALIDA}")


if __name__ == "__main__":
    main()
