/* =========================================================
   Contador de apoyos a las propuestas de pccoquimbo.cl
   Cloudflare Worker + base de datos D1 (vinculada como "DB").

   GET  /?ids=a,b,c  -> { "a": 12, "b": 0, "c": 3 }
   POST /?id=a       -> { "id": "a", "total": 13 }

   Límite: cada conexión puede sumar hasta LIMITE_DIARIO apoyos
   por propuesta al día (en los celulares muchas personas comparten
   la misma dirección IP, por eso no es 1). No se guardan IP:
   solo una huella cifrada que se borra después de un día.
   ========================================================= */

const ORIGENES = [
  "https://pccoquimbo.cl",
  "https://www.pccoquimbo.cl",
  "https://monserratcastroc.github.io",
];
const LIMITE_DIARIO = 10;
const ID_VALIDO = /^[a-z0-9-]{1,80}$/;

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const origen = req.headers.get("Origin") || "";
    const cors = {
      "Access-Control-Allow-Origin": ORIGENES.includes(origen) ? origen : ORIGENES[0],
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      "Vary": "Origin",
    };
    const json = (datos, estado = 200) =>
      new Response(JSON.stringify(datos), {
        status: estado,
        headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "no-store" },
      });

    if (req.method === "OPTIONS") return new Response(null, { headers: cors });

    if (req.method === "GET") {
      const ids = (url.searchParams.get("ids") || "")
        .split(",").filter(i => ID_VALIDO.test(i)).slice(0, 50);
      const salida = Object.fromEntries(ids.map(i => [i, 0]));
      if (!ids.length) return json(salida);
      const { results } = await env.DB
        .prepare(`SELECT id, total FROM apoyos WHERE id IN (${ids.map(() => "?").join(",")})`)
        .bind(...ids).all();
      for (const r of results) salida[r.id] = r.total;
      return json(salida);
    }

    if (req.method === "POST") {
      if (!ORIGENES.includes(origen)) return json({ error: "origen no permitido" }, 403);
      const id = url.searchParams.get("id") || "";
      if (!ID_VALIDO.test(id)) return json({ error: "id no válido" }, 400);

      const dia = new Date().toISOString().slice(0, 10);
      const ip = req.headers.get("CF-Connecting-IP") || "";
      const huella = await sha256(`${ip}|${dia}|${env.SAL || "pc-coquimbo"}`);

      const lim = await env.DB
        .prepare("INSERT INTO limite (clave, dia, n) VALUES (?, ?, 1) " +
                 "ON CONFLICT(clave) DO UPDATE SET n = n + 1 RETURNING n")
        .bind(`${id}|${huella}`, dia).first();

      let total;
      if (lim.n > LIMITE_DIARIO) {
        const fila = await env.DB.prepare("SELECT total FROM apoyos WHERE id = ?").bind(id).first();
        total = fila ? fila.total : 0;
      } else {
        const fila = await env.DB
          .prepare("INSERT INTO apoyos (id, total) VALUES (?, 1) " +
                   "ON CONFLICT(id) DO UPDATE SET total = total + 1 RETURNING total")
          .bind(id).first();
        total = fila.total;
      }

      // De vez en cuando, borra las huellas de días anteriores.
      if (Math.random() < 0.05) {
        await env.DB.prepare("DELETE FROM limite WHERE dia < ?").bind(dia).run();
      }
      return json({ id, total });
    }

    return json({ error: "método no permitido" }, 405);
  },
};

async function sha256(texto) {
  const datos = new TextEncoder().encode(texto);
  const hash = await crypto.subtle.digest("SHA-256", datos);
  return [...new Uint8Array(hash)].map(b => b.toString(16).padStart(2, "0")).join("");
}
