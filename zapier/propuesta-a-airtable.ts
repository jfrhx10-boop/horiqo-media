import { defineDurable } from "@zapier/zapier-durable";
import { createZapierSdk } from "@zapier/zapier-sdk";
import { z } from "zod";

const sdk = createZapierSdk();

const AIRTABLE_APP_KEY = "AirtableCLIAPI";
const AIRTABLE_CONNECTION = "airtable_horiqo";
const BASE_ID = "appXowydYacjo83sp"; // horiqo · Propuestas web
const TABLE_ID = "tbldeqdLnYW5QppnO"; // Propuestas
const GITHUB_APP_KEY = "GitHubCLIAPI";
const GITHUB_CONNECTION = "github_horiqo";
const REPO = "jfrhx10-boop/horiqo-media";
const RESEND_APP_KEY = "App178572CLIAPI";
const RESEND_CONNECTION = "resend_horiqo";
const AVISAR_A = "jfrhx10@gmail.com"; // Juan revisa cada propuesta antes de enviarla

const SECTORES = ["Restaurante o bar", "Clínica o salud", "Distribución o recambios", "Autónomo o servicios", "Comercio o tienda", "Otro"];

// Lo que envía el plugin horiqo-propuestas (todo opcional: nunca se para por un campo que falte)
const txt = z.union([z.string(), z.number(), z.boolean()]).nullable().optional();
const InputSchema = z
  .object({
    id: txt, negocio: txt, nombre: txt, email: txt, telefono: txt,
    sector: txt, detalle: txt, precio: txt, tipoWeb: txt, extras: txt, plazo: txt,
    dominio: txt, dominioNombre: txt, dominio_web: txt, url: txt, estado: txt, fecha: txt,
    portada_url: txt, fotos_urls: txt, logo_url: txt, archivos_urls: txt,
  })
  .loose();

const limpio = (t: string, max = 60) => t.replace(/(https?:\/\/|www\.)\S*/gi, "").replace(/[\r\n<>]/g, " ").trim().slice(0, max);
const s = (v: unknown) => (v === null || v === undefined ? "" : String(v).trim());
const urls = (v: unknown) => s(v).split(/[\s,]+/).filter((u) => /^https:\/\//.test(u));

// Claves que no aportan al leerlas en Airtable (o que ya van en su columna)
const OCULTAS = new Set(["token", "codigo", "acepta", "verificado", "pagina", "fotos", "logo", "cartaArchivos", "fotos_b64", "logo_b64"]);
const B64 = /^[A-Za-z0-9+/=\s]+$/;
const lista = (v: unknown): string[] => (Array.isArray(v) ? v : typeof v === "string" && v ? v.split(",") : []).map((x) => String(x).replace(/\s/g, "")).filter((x) => x.length > 100 && B64.test(x));

const workflow = defineDurable({
  name: "horiqo-propuesta-a-airtable",
  inputSchema: InputSchema,
  run: async (ctx, rawInput) => {
    const input = InputSchema.parse(rawInput ?? {});
    const negocio = s(input.negocio);
    const email = s(input.email);
    if (!negocio && !email) return { skipped: true, reason: "sin-datos" };

    const sector = SECTORES.includes(s(input.sector)) ? s(input.sector) : "Otro";
    const precio = Number(s(input.precio).replace(/[^\d.]/g, "")) || 249;
    const web = urls(input.url)[0] ?? "";
    const fotos = urls(input.fotos_urls);
    const portada = urls(input.portada_url)[0] ?? fotos[0] ?? "";
    const dominio = s(input.dominioNombre) || s(input.dominio) || s(input.dominio_web);
    const idWp = Number(s(input.id)) || undefined;

    const respuestas = Object.entries(rawInput && typeof rawInput === "object" ? (rawInput as Record<string, unknown>) : {})
      .filter(([k, v]) => !OCULTAS.has(k) && s(v) !== "" && s(v).length < 2000)
      .map(([k, v]) => `${k}: ${typeof v === "object" ? JSON.stringify(v) : s(v)}`)
      .join("\n");

    // Enlace secreto de la maqueta: 20 letras/números al azar (se guarda en el diario para que no cambie al reintentar)
    const token = await ctx.step("create-maqueta-token", async () => {
      const abc = "abcdefghijkmnopqrstuvwxyz23456789";
      const bytes = crypto.getRandomValues(new Uint8Array(20));
      return Array.from(bytes, (b) => abc[b % abc.length]).join("");
    });
    
    // Fotos y logo: llegan reducidos en base64 (horiqo.com no deja bajarlos desde fuera) y se guardan junto a la maqueta
    const crudo = rawInput && typeof rawInput === "object" ? (rawInput as Record<string, unknown>) : {};
    const subir = (ruta: string, contenido: string) =>
      sdk.fetch(`https://api.github.com/repos/${REPO}/contents/maquetas/${token}/${ruta}`, {
        connection: GITHUB_CONNECTION,
        method: "PUT",
        headers: { Accept: "application/vnd.github+json", "Content-Type": "application/json" },
        body: JSON.stringify({ message: `Foto de maqueta ${token}: ${ruta}`, content: contenido }),
      }).then(async (r) => ({ ok: r.ok, status: r.status }));
    const fotosB64 = lista(crudo.fotos_b64).slice(0, 8);
    const fotosLocales: string[] = [];
    for (const [i, b64] of fotosB64.entries()) {
      const r = await ctx.step(`upload-foto-${i}`, async () => subir(`fotos/c${i}.jpg`, b64));
      if (r.ok) fotosLocales.push(`fotos/c${i}.jpg`);
    }
    const logoB64 = lista(crudo.logo_b64)[0] ?? "";
    let logoLocal = "";
    if (logoB64) {
      const r = await ctx.step("upload-logo", async () => subir("fotos/logo.png", logoB64));
      if (r.ok) logoLocal = "fotos/logo.png";
    }

    // Lo que necesita la maqueta (sin email ni datos de la verificación)
    const pedido: Record<string, unknown> = Object.fromEntries(
      Object.entries(crudo).filter(([k]) => !OCULTAS.has(k) && k !== "email"),
    );
    if (fotosLocales.length) pedido.fotos_urls = fotosLocales;
    if (logoLocal) pedido.logo_url = logoLocal;

    await ctx.step("request-maqueta-github", async () =>
      sdk.runAction({
        appKey: GITHUB_APP_KEY,
        actionType: "write",
        actionKey: "create_file",
        connection: GITHUB_CONNECTION,
        inputs: {
          repo: REPO,
          path: `propuestas-datos/${token}.json`,
          message: `Datos de propuesta: ${(negocio || "propuesta").slice(0, 60)}`,
          content: JSON.stringify(pedido, null, 1),
        },
      }),
    );

    // Solo se mandan los campos con valor (Airtable rechaza fechas o adjuntos vacíos)
    const campos = Object.fromEntries(Object.entries({
      fields__fldGeDGfpIuKtPIzC: negocio || "(sin nombre)",
      fields__fldoWLepNdcShLTQJ: s(input.estado) === "cola" ? "En cola" : "Nueva",
      fields__fldsbkI2JWr5W3z9e: s(input.fecha),
      fields__fldUiJNc242399mVU: s(input.nombre),
      fields__fldK7uvmLRyOZcIbJ: email,
      fields__fldGgQK2Vs10e5Rz1: s(input.telefono),
      fields__fldRc3gLBPGnATTbs: sector,
      fields__fldkGo09gdMEAPIuI: s(input.detalle),
      fields__fldKWo0ir6fUfpVTQ: String(precio),
      fields__fldgxcTwXcWDdaPsx: s(input.tipoWeb),
      fields__fldaCrpndjKDIgwUq: s(input.extras),
      fields__fldsGurWdajO5Oa7I: s(input.plazo),
      fields__fldk9nGCCrbcty0Uk: dominio,
      fields__fldnDT98ZRKz52Ju5: web,
      fields__fld9UQGkfpNQPR7La: portada,
      fields__flddbR8MVeCllsfva: fotos.join(","),
      fields__fldFGuY39AQj9DnCB: urls(input.logo_url)[0] ?? "",
      fields__fld6TzOzKv59aFYWj: urls(input.archivos_urls).join("\n"),
      fields__fldwuZmhHfD4EItpT: idWp ? String(idWp) : "",
      fields__fldkwdnM8LThC2bhm: respuestas,
    }).filter(([, v]) => v !== ""));

    const fila = await ctx.step("create-airtable-propuesta", async () =>
      sdk.runAction({
        appKey: AIRTABLE_APP_KEY,
        actionType: "write",
        actionKey: "createRecord",
        connection: AIRTABLE_CONNECTION,
        inputs: { applicationId: BASE_ID, tableName: TABLE_ID, ...campos },
      }),
    );

    const recordId = s((fila.data[0] as Record<string, unknown> | undefined)?.id);
    const vars = {
      NEGOCIO: limpio(negocio) || "(sin nombre)", SECTOR: sector, 
      NOMBRE: limpio(s(input.nombre)), TELEFONO: limpio(s(input.telefono), 20), EMAIL: limpio(email, 80),
      DETALLE: limpio(s(input.detalle)) || "—", TIPO_WEB: limpio(s(input.tipoWeb)) || "—",
      EXTRAS: limpio(s(input.extras), 300) || "Ninguno", PLAZO: limpio(s(input.plazo)) || "—",
      FOTOS: fotos.length ? `${fotos.length}` : "No (usa fotos de banco)", PRECIO: String(precio),
      AIRTABLE_URL: recordId ? `https://airtable.com/${BASE_ID}/${TABLE_ID}/${recordId}` : `https://airtable.com/${BASE_ID}/${TABLE_ID}`,
    };

    // Aviso a Juan: la web se hace a medida (no hay maqueta automática); Maqueta se rellena cuando esté lista
    const filas = [["Negocio", vars.NEGOCIO], ["Sector", `${vars.SECTOR} · ${vars.DETALLE}`], ["Contacto", `${vars.NOMBRE} · ${vars.TELEFONO} · ${vars.EMAIL}`],
      ["Tipo de web", vars.TIPO_WEB], ["Extras", vars.EXTRAS], ["Plazo", vars.PLAZO], ["Fotos", fotosLocales.length ? `${fotosLocales.length} guardadas` : vars.FOTOS], ["Web actual", web.replace(/^https?:\/\//, "").slice(0, 80) || "—"], ["Precio", `${vars.PRECIO} € + IVA`]];
    const esc = (t: string) => t.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c] as string);
    await ctx.step("send-review-email", async () =>
      sdk.runAction({
        appKey: RESEND_APP_KEY,
        actionType: "write",
        actionKey: "send_email",
        connection: RESEND_CONNECTION,
        inputs: {
          from: "horiqo <info@horiqo.com>", to: [AVISAR_A],
          subject: `Nueva propuesta: ${vars.NEGOCIO} · ${vars.PRECIO} €`,
          html: `<div style="font-family:Arial,sans-serif;max-width:560px;color:#16181d"><p style="font-size:20px;font-weight:bold">Nueva propuesta: ${esc(vars.NEGOCIO)}</p><p>La web se hace a medida. Pídele a Claude «haz la web de ${esc(vars.NEGOCIO)}» y te mandará la maqueta y la ficha (WordPress o HTML, qué hace falta) para revisar.</p><table style="border-collapse:collapse;width:100%">${filas.map(([a, b]) => `<tr><td style="padding:6px 0;color:#5d636e;border-bottom:1px solid #e5e7eb">${esc(a)}</td><td style="padding:6px 0;text-align:right;font-weight:bold;border-bottom:1px solid #e5e7eb">${esc(b)}</td></tr>`).join("")}</table><p><a href="${vars.AIRTABLE_URL}">Ver la fila en Airtable</a> · código ${token}</p></div>`,
          text: filas.map(([a, b]) => `${a}: ${b}`).join("\n") + `\n\nAirtable: ${vars.AIRTABLE_URL}\nCódigo: ${token}`,
          tags: { tipo: "revision" },
        },
      }),
    );

    return { airtable: recordId || null, negocio, sector, precio, codigo: token };
  },
});

export default workflow;
