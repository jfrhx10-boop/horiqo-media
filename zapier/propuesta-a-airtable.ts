import { defineDurable } from "@zapier/zapier-durable";
import { createZapierSdk } from "@zapier/zapier-sdk";
import { z } from "zod";

const sdk = createZapierSdk();

const AIRTABLE_APP_KEY = "AirtableCLIAPI";
const AIRTABLE_CONNECTION = "airtable_horiqo";
const BASE_ID = "appXowydYacjo83sp"; // horiqo · Propuestas web
const TABLE_ID = "tbldeqdLnYW5QppnO"; // Propuestas

const SECTORES = ["Restaurante o bar", "Clínica o salud", "Distribución o recambios", "Autónomo o servicios", "Comercio o tienda", "Otro"];

// Lo que envía el plugin horiqo-propuestas (todo opcional: nunca se para por un campo que falte)
const txt = z.union([z.string(), z.number(), z.boolean()]).nullable().optional();
const InputSchema = z
  .object({
    id: txt, negocio: txt, nombre: txt, email: txt, telefono: txt,
    sector: txt, detalle: txt, precio: txt, tipoWeb: txt, extras: txt, plazo: txt,
    dominio: txt, dominioNombre: txt, url: txt, estado: txt, fecha: txt,
    portada_url: txt, fotos_urls: txt, logo_url: txt, archivos_urls: txt,
  })
  .loose();

const s = (v: unknown) => (v === null || v === undefined ? "" : String(v).trim());
const urls = (v: unknown) => s(v).split(/[\s,]+/).filter((u) => /^https:\/\//.test(u));

// Claves que no aportan al leerlas en Airtable (o que ya van en su columna)
const OCULTAS = new Set(["token", "codigo", "acepta", "verificado", "pagina", "fotos", "logo", "cartaArchivos"]);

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
    const dominio = s(input.dominioNombre) || s(input.dominio);
    const idWp = Number(s(input.id)) || undefined;

    const respuestas = Object.entries(rawInput && typeof rawInput === "object" ? (rawInput as Record<string, unknown>) : {})
      .filter(([k, v]) => !OCULTAS.has(k) && s(v) !== "" && s(v).length < 2000)
      .map(([k, v]) => `${k}: ${typeof v === "object" ? JSON.stringify(v) : s(v)}`)
      .join("\n");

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

    return { airtable: fila.data[0]?.id ?? null, negocio, sector, precio };
  },
});

export default workflow;
