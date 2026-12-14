# Partido Comunista de Chile · Región de Coquimbo

Sitio web regional. Es una sola página (`index.html`) con las imágenes incluidas dentro del mismo archivo, así que no necesita nada más para funcionar.

## Publicar con GitHub Pages
1. En el repositorio: **Settings → Pages**.
2. En *Source* elige **Deploy from a branch**, rama `main`, carpeta `/ (root)` y guarda.
3. En un par de minutos el sitio queda en `https://monserratcastroc.github.io/pc-coquimbo/`.

## Dominio propio
1. Escribe el dominio en el archivo `CNAME` (ya está configurado con `pccoquimbo.cl`).
2. En el proveedor del dominio crea estos registros DNS:
   - Cuatro registros **A** para el dominio raíz: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - Un registro **CNAME** para `www` apuntando a `monserratcastroc.github.io`
3. En **Settings → Pages** escribe el dominio en *Custom domain* y activa **Enforce HTTPS** cuando aparezca la opción.

## Editar datos
Al final de `index.html` está la configuración (`CONFIG`: correo, Instagram, Facebook, WhatsApp) y la lista de autoridades (`PERSONAS`).
