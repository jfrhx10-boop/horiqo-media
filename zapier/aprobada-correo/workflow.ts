import { defineDurable } from "@zapier/zapier-durable";
import { createZapierSdk } from "@zapier/zapier-sdk";
import { z } from "zod";
import { PROPUESTA, RECORDATORIO } from "./lib/correos.ts";

const sdk = createZapierSdk();

const AIRTABLE = "AirtableCLIAPI";
const AIRTABLE_CONNECTION = "airtable_horiqo";
const RESEND = "App178572CLIAPI";
const RESEND_CONNECTION = "resend_horiqo";
const BASE_ID = "appXowydYacjo83sp";
const TABLE_ID = "tbldeqdLnYW5QppnO";
const F_ESTADO = "fields__fldoWLepNdcShLTQJ";
const F_CORREO = "fields__fldKMUs7VBYYIgFz7";
const F_RECORDATORIO = "fields__fldCmHzc9kxhpuCdQ";
const DE = "horiqo <info@horiqo.com>";
const DIAS_RECORDATORIO = 3;

// Fila de Airtable tal como la manda el trigger (claves = nombre de columna)
const txt = z.union([z.string(), z.number()]).nullable().optional();
const InputSchema = z
  .object({
    record_id: txt, Estado: txt, Negocio: txt, Nombre: txt, Email: txt, Maqueta: txt,
    "Tipo de web": txt, Extras: txt, Plazo: txt, Precio: txt, "Correo enviado": txt,
  })
  .loose();

const s = (v: unknown) => (v === null || v === undefined ? "" : String(v).trim());
const esc = (t: string) => t.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c] as string);
// Igual que el plugin: nada de enlaces ni saltos en lo que escribió el cliente
const limpio = (t: string, max = 60) => t.replace(/(https?:\/\/|www\.)\S*/gi, "").replace(/[\r\n<>]/g, " ").trim().slice(0, max);
const rellenar = (plantilla: string, vars: Record<string, string>, html: boolean) =>
  plantilla.replace(/\{\{\{([A-Z_]+)\}\}\}/g, (_, k) => (html ? esc(vars[k] ?? "") : vars[k] ?? ""));

const workflow = defineDurable({
  name: "horiqo-propuesta-aprobada-correo",
  inputSchema: InputSchema,
  run: async (ctx, rawInput) => {
    const fila = InputSchema.parse(rawInput ?? {});
    const id = s(fila.record_id);
    const email = s(fila.Email);
    const maqueta = s(fila.Maqueta);

    if (s(fila.Estado) !== "Aprobada") return { skipped: true, reason: "no-aprobada" };
    if (s(fila["Correo enviado"])) return { skipped: true, reason: "ya-enviado" };
    if (!id || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return { skipped: true, reason: "sin-email" };
    if (!/^https:\/\//.test(maqueta)) return { skipped: true, reason: "sin-maqueta" };

    const vars = {
      NOMBRE: limpio(s(fila.Nombre).split(" ")[0] || "", 40),
      NEGOCIO: limpio(s(fila.Negocio)) || "tu negocio",
      MAQUETA_URL: maqueta,
      TIPO_WEB: s(fila["Tipo de web"]) === "wordpress" ? "WordPress" : s(fila["Tipo de web"]) === "tienda-wordpress" ? "Tienda online (WordPress)" : s(fila["Tipo de web"]) === "light" ? "Web Light" : s(fila["Tipo de web"]) || "Web Light",
      EXTRAS: limpio(s(fila.Extras), 300) || "Ninguno",
      PLAZO: limpio(s(fila.Plazo)) || "A convenir",
      PRECIO: String(Number(s(fila.Precio)) || 249),
    };

    await ctx.step("send-propuesta-email", async () =>
      sdk.runAction({
        appKey: RESEND,
        actionType: "write",
        actionKey: "send_email",
        connection: RESEND_CONNECTION,
        inputs: {
          from: DE, reply_to: "info@horiqo.com", to: [email],
          subject: rellenar(PROPUESTA.asunto, vars, false),
          html: rellenar(PROPUESTA.html, vars, true),
          text: rellenar(PROPUESTA.texto, vars, false),
          tags: { tipo: "propuesta" },
        },
      }),
    );

    const enviadoEn = await ctx.step("capture-sent-at", async () => new Date().toISOString());

    await ctx.step("mark-propuesta-sent", async () =>
      sdk.runAction({
        appKey: AIRTABLE,
        actionType: "write",
        actionKey: "updateRecord",
        connection: AIRTABLE_CONNECTION,
        inputs: { applicationId: BASE_ID, tableName: TABLE_ID, rowId: id, [F_ESTADO]: "Enviada", [F_CORREO]: enviadoEn },
      }),
    );

    await ctx.wait("wait-before-reminder", DIAS_RECORDATORIO * 24 * 3600);

    const ahora = await ctx.step("find-propuesta-record", async () =>
      sdk.runAction({
        appKey: AIRTABLE,
        actionType: "read",
        actionKey: "findRecordById",
        connection: AIRTABLE_CONNECTION,
        inputs: { applicationId: BASE_ID, tableName: TABLE_ID, recordId: id },
      }),
    );
    const actual = (ahora.data[0] ?? {}) as Record<string, unknown>;
    const estadoAhora = s((actual.fields as Record<string, unknown> | undefined)?.Estado ?? actual.Estado);
    const yaRecordado = s((actual.fields as Record<string, unknown> | undefined)?.["Recordatorio enviado"] ?? actual["Recordatorio enviado"]);
    if (estadoAhora !== "Enviada" || yaRecordado) return { enviado: true, recordatorio: false, estado: estadoAhora };

    await ctx.step("send-recordatorio-email", async () =>
      sdk.runAction({
        appKey: RESEND,
        actionType: "write",
        actionKey: "send_email",
        connection: RESEND_CONNECTION,
        inputs: {
          from: DE, reply_to: "info@horiqo.com", to: [email],
          subject: rellenar(RECORDATORIO.asunto, vars, false),
          html: rellenar(RECORDATORIO.html, vars, true),
          text: rellenar(RECORDATORIO.texto, vars, false),
          tags: { tipo: "recordatorio" },
        },
      }),
    );

    const recordadoEn = await ctx.step("capture-reminded-at", async () => new Date().toISOString());

    await ctx.step("mark-recordatorio-sent", async () =>
      sdk.runAction({
        appKey: AIRTABLE,
        actionType: "write",
        actionKey: "updateRecord",
        connection: AIRTABLE_CONNECTION,
        inputs: { applicationId: BASE_ID, tableName: TABLE_ID, rowId: id, [F_RECORDATORIO]: recordadoEn },
      }),
    );

    return { enviado: true, recordatorio: true };
  },
});

export default workflow;
