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

## Botón «Apoyo esta propuesta»
Las notas con la etiqueta *Propuesta* muestran un botón para que la gente apoye la propuesta, con un contador. Los apoyos se guardan en Cloudflare (Worker + base de datos D1, plan gratuito). Ya está activo: cuenta de Cloudflare pccoquimbo05@gmail.com, Worker `apoyos-pc`, base D1 `apoyos-pc`. Si `CONFIG.apoyos` queda vacío, el botón no aparece.

1. En Cloudflare: **Storage & Databases → D1 → Create** y crea una base llamada `apoyos-pc`.
2. Abre la base, entra a **Console**, pega el contenido de `cloudflare/tablas.sql` y ejecútalo.
3. **Workers & Pages → Create → Worker** (plantilla «Hello World»), nómbralo `apoyos-pc` y despliégalo. Luego **Edit code**, reemplaza todo por `cloudflare/apoyos-worker.js` y vuelve a desplegar.
4. En el Worker: **Settings → Bindings → Add → D1 database**, nombre de variable `DB`, base `apoyos-pc`. Guarda.
5. Copia la dirección del Worker (algo como `https://apoyos-pc.TU-CUENTA.workers.dev`) y pégala en `CONFIG.apoyos`, al final de `index.html`.

Cada nueva nota de Propuesta recibe el botón sola. Para que el contador no se pierda si cambias el título, ponle un `data-id` fijo (por ejemplo `data-id="ife-cesantes"`).

## Vista previa en WhatsApp y redes
Cada nota tiene una página de enlace en `n/<id>/` y una imagen en `og/<id>.jpg`; el botón «Compartir» entrega ese enlace. Después de agregar o cambiar una nota hay que correr `python3 herramientas/vistas_previas.py` y subir también las carpetas `n` y `og`. Si se olvida, el enlace igual lleva a la nota, pero sin vista previa.
