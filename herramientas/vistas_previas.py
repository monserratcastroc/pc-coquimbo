#!/usr/bin/env python3
"""Genera la vista previa (WhatsApp, Facebook, X) de cada nota de Actualidad.

Uso, desde la carpeta del repositorio y después de agregar o cambiar una nota:
    pip install playwright pillow && playwright install chromium
    python3 herramientas/vistas_previas.py

Lee index.html y crea:
    og/portada.jpg     imagen de la portada
    og/<id>.jpg        imagen de cada nota (1200x630)
    n/<id>/index.html  página de enlace: lleva título, bajada e imagen, y
                       manda al visitante a pccoquimbo.cl/#<id>
"""
import html, io, os, pathlib, sys
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITIO = "https://pccoquimbo.cl"
FUENTES = os.environ.get("FUENTES")  # opcional: node_modules con @fontsource

CSS = """
*{animation:none!important;transition:none!important}
body>*:not(main):not(#og),main>*:not(.hero){display:none!important}
.hero{position:fixed!important;inset:0!important;height:630px!important;min-height:0!important}
.hero .wrap{display:none!important}
#og{position:fixed;inset:0;z-index:99;padding:52px 60px;display:flex;flex-direction:column;font-family:var(--titulo);color:var(--azul)}
#og .m{display:flex;align-items:center;gap:18px;font-weight:700;font-size:27px;line-height:1.2}
#og .m img{height:76px;width:auto}
#og .m small{display:block;color:var(--rojo);font-size:19px;letter-spacing:.08em;text-transform:uppercase}
#og .c{flex:1;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:20px;width:730px}
#og .p{background:var(--rojo);color:#fff;border-radius:99px;padding:7px 20px;font-weight:700;font-size:21px}
#og h1{font-size:var(--t);line-height:1.12;margin:0;letter-spacing:-.02em;font-weight:700;color:var(--azul);text-wrap:balance}
#og h1 b{color:var(--rojo)}
#og .u{font-size:23px;font-weight:700;color:var(--rojo)}
#og .g{position:absolute;right:56px;top:45px;height:540px;width:auto;border-radius:12px;box-shadow:0 14px 40px rgba(22,33,61,.32)}
#og.con .c{width:590px}
#og .b{position:absolute;left:0;right:0;bottom:0;height:12px;background:var(--rojo)}
"""

PINTAR = """async ({titulo, pill, img}) => {
  document.getElementById('og')?.remove();
  const o = document.createElement('div'); o.id = 'og';
  const logo = document.querySelector('.marca img').src;
  o.innerHTML = '<div class="m"><img src="'+logo+'"><span>Partido Comunista de Chile<small>Región de Coquimbo</small></span></div>'
    + '<div class="c"><span class="p"></span><h1></h1></div><div class="u">pccoquimbo.cl</div><div class="b"></div>';
  if (pill) o.querySelector('.p').textContent = pill; else o.querySelector('.p').remove();
  const h = o.querySelector('h1');
  if (titulo) h.textContent = titulo; else h.innerHTML = 'No dejar a<br><b>nadie atrás</b>';
  if (img) { o.classList.add('con'); const g = new Image(); g.className = 'g'; g.src = img; o.appendChild(g); await g.decode(); }
  document.body.appendChild(o);
  await document.fonts.ready;
  let t = titulo ? 60 : 98; const c = o.querySelector('.c');
  const alto = 350;
  do { o.style.setProperty('--t', t + 'px'); t -= 2; }
  while (t > 28 && (h.offsetHeight > alto - 60 || h.scrollWidth > c.clientWidth));
  await Promise.all([...o.querySelectorAll('img')].map(i => i.decode()));
}"""

NOTAS = """() => [...document.querySelectorAll('.nota')].map(n => ({
  id: n.id, titulo: n.querySelector('h3').textContent.trim(),
  pill: n.querySelector('.pill')?.textContent.trim() || '',
  bajada: (n.querySelector('.cuerpo > p')?.textContent || '').trim().replace(/\\s+/g, ' '),
  fecha: n.querySelector('time')?.getAttribute('datetime') || '',
  img: n.querySelector('.cuerpo > a > img')?.getAttribute('src') || ''
}))"""


def recortar(t, n=190):
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:. ") + "…"


def pagina(n):
    e = lambda s: html.escape(s, quote=True)
    url, img, destino = f"{SITIO}/n/{n['id']}/", f"{SITIO}/og/{n['id']}.jpg", f"/#{n['id']}"
    t, d = e(n["titulo"]), e(recortar(n["bajada"]))
    fecha = f'\n<meta property="article:published_time" content="{e(n["fecha"])}">' if n["fecha"] else ""
    return f"""<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t} · PC Coquimbo</title>
<meta name="description" content="{d}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="PC Coquimbo">
<meta property="og:locale" content="es_CL">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{t}">{fecha}
<meta name="twitter:card" content="summary_large_image">
<script>location.replace("{destino}")</script>
</head>
<body style="font-family:sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem">
<h1>{t}</h1>
<p>{d}</p>
<p><a href="{destino}">Leer en pccoquimbo.cl</a></p>
</body>
</html>
"""


def ruta(r):
    u = r.request.url
    if FUENTES and "/npm/@fontsource" in u:
        p = pathlib.Path(FUENTES) / u.split("/npm/")[1].replace("@5/", "/")
        if p.exists():
            return r.fulfill(path=p, headers={"access-control-allow-origin": "*",
                             "content-type": "text/css" if p.suffix == ".css" else "font/woff2"})
    if u.startswith("file:") or "cdn.jsdelivr.net" in u:
        return r.continue_()
    r.abort()


def main():
    (RAIZ / "og").mkdir(exist_ok=True)
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page(viewport={"width": 1200, "height": 630})
        pg.route("**/*", ruta)
        pg.goto((RAIZ / "index.html").as_uri(), wait_until="load")
        pg.wait_for_timeout(4000)
        notas = pg.evaluate(NOTAS)
        pg.add_style_tag(content=CSS)
        for n in [{"id": "portada", "titulo": "", "pill": "", "img": ""}] + notas:
            foto = Image.open(RAIZ / n["img"]).convert("RGB") if n["img"] else None
            if foto and foto.width > foto.height:  # foto horizontal: va completa, sin diseño
                im = ImageOps.fit(foto, (1200, 630), Image.LANCZOS, centering=(0.5, 0.6))
            else:
                pg.evaluate(PINTAR, n)
                im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
            im.save(RAIZ / "og" / f"{n['id']}.jpg", quality=84, optimize=True, progressive=False)
            if n["id"] != "portada":
                d = RAIZ / "n" / n["id"]
                d.mkdir(parents=True, exist_ok=True)
                (d / "index.html").write_text(pagina(n), encoding="utf-8")
        nav.close()
    print(len(notas), "notas listas")


if __name__ == "__main__":
    sys.exit(main())
