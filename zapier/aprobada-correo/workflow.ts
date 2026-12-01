import { defineDurable } from "@zapier/zapier-durable";
import { createZapierSdk } from "@zapier/zapier-sdk";
import { z } from "zod";
import { PROPUESTA, RECORDATORIO, ENVIADA, rellenar, limpio } from "./lib/correos.ts";

const sdk = createZapierSdk();

const AIRTABLE = "AirtableCLIAPI";
const AIRTABLE_CONNECTION = "airtable_horiqo";
const RESEND = "App178572CLIAPI";
const RESEND_CONNECTION = "resend_horiqo";
const GITHUB = "GitHubCLIAPI";
const GITHUB_CONNECTION = "github_horiqo";
const REPO = "jfrhx10-boop/horiqo-media";
const BASE_ID = "appXowydYacjo83sp";
const TABLE_ID = "tbldeqdLnYW5QppnO";
const F_ESTADO = "fields__fldoWLepNdcShLTQJ";
const F_CORREO = "fields__fldKMUs7VBYYIgFz7";
const F_RECORDATORIO = "fields__fldCmHzc9kxhpuCdQ";
const DE = "horiqo <info@horiqo.com>";
const AVISAR_A = "jfrhx10@gmail.com";
const HORAS = 3600;
const VIDA = 48 * HORAS; // la propuesta dura 48 horas desde que se envía
const RECORDAR = 24 * HORAS; // recordatorio a mitad de camino

// Fila de Airtable tal como la manda el trigger (claves = nombre de columna)
const txt = z.union([z.string(), z.number()]).nullable().optional();
const InputSchema = z
  .object({
    record_id: txt, Estado: txt, Negocio: txt, Nombre: txt, Email: txt, "Teléfono": txt, Maqueta: txt,
    "Tipo de web": txt, Extras: txt, Plazo: txt, Precio: txt, "Correo enviado": txt,
  })
  .loose();

const s = (v: unknown) => (v === null || v === undefined ? "" : String(v).trim());
const campo = (r: Record<string, unknown>, k: string) => s((r.fields as Record<string, unknown> | undefined)?.[k] ?? r[k]);

const workflow = defineDurable({
  name: "horiqo-propuesta-aprobada-correo",
  inputSchema: InputSchema,
  run: async (ctx, rawInput) => {
    const fila = InputSchema.parse(rawInput ?? {});
    const id = s(fila.record_id);
    const email = s(fila.Email);
    const maqueta = s(fila.Maqueta);
    const token = (maqueta.match(/\/([a-z0-9]{16,40})\/?$/) ?? [])[1] ?? "";

    if (s(fila.Estado) !== "Aprobada") return { skipped: true, reason: "no-aprobada" };
    if (s(fila["Correo enviado"])) return { skipped: true, reason: "ya-enviado" };
    if (!id || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return { skipped: true, reason: "sin-email" };
    if (!/^https:\/\//.test(maqueta)) return { skipped: true, reason: "sin-maqueta" };

    const tipo = s(fila["Tipo de web"]);
    const vars: Record<string, string> = {
      NOMBRE: limpio(s(fila.Nombre).split(" ")[0] || "", 40),
      NEGOCIO: limpio(s(fila.Negocio)) || "tu negocio",
      MAQUETA_URL: maqueta,
      TIPO_WEB: tipo === "wordpress" ? "WordPress" : tipo === "tienda-wordpress" ? "Tienda online (WordPress)" : tipo === "light" ? "Web Light" : tipo || "Web Light",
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

    const fechas = await ctx.step("capture-sent-at", async () => {
      const ahora = Date.now();
      const caduca = new Date(ahora + VIDA * 1000);
      return {
        enviado: new Date(ahora).toISOString(),
        caduca: caduca.toISOString(),
        caducaTexto: new Intl.DateTimeFormat("es-ES", { timeZone: "Europe/Madrid", weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" }).format(caduca),
      };
    });

    // La maqueta muestra la cuenta atrás en cuanto existe caduca.json
    if (token) {
      await ctx.step("start-maqueta-countdown", async () =>
        sdk.runAction({
          appKey: GITHUB,
          actionType: "write",
          actionKey: "create_file",
          connection: GITHUB_CONNECTION,
          inputs: { repo: REPO, path: `maquetas/${token}/caduca.json`, message: `Cuenta atrás: ${vars.NEGOCIO}`, content: JSON.stringify({ caduca: fechas.caduca }) },
        }),
      );
    }

    await ctx.step("mark-propuesta-sent", async () =>
      sdk.runAction({
        appKey: AIRTABLE,
        actionType: "write",
        actionKey: "updateRecord",
        connection: AIRTABLE_CONNECTION,
        inputs: { applicationId: BASE_ID, tableName: TABLE_ID, rowId: id, [F_ESTADO]: "Enviada", [F_CORREO]: fechas.enviado },
      }),
    );

    // A Juan: aviso con el botón de WhatsApp ya escrito para el cliente
    const tel = s(fila["Teléfono"]).replace(/\D/g, "").replace(/^(?=[6789]\d{8}$)/, "34");
    const mensaje = `Hola ${vars.NOMBRE || ""}, soy Juan Fernando de horiqo. Te acabo de enviar por correo la propuesta de web para ${vars.NEGOCIO}. También la tienes aquí: ${maqueta} Está disponible 48 horas. ¿Qué te parece?`.replace(/\s+/g, " ");
    const whatsapp = tel ? `https://wa.me/${tel}?text=${encodeURIComponent(mensaje)}` : `https://wa.me/?text=${encodeURIComponent(mensaje)}`;
    await ctx.step("send-whatsapp-to-juan", async () =>
      sdk.runAction({
        appKey: RESEND,
        actionType: "write",
        actionKey: "send_email",
        connection: RESEND_CONNECTION,
        inputs: {
          from: DE, to: [AVISAR_A],
          subject: rellenar(ENVIADA.asunto, { ...vars, NOMBRE: limpio(s(fila.Nombre)) }, false),
          html: rellenar(ENVIADA.html, { ...vars, NOMBRE: limpio(s(fila.Nombre)) || "El cliente", CADUCA: fechas.caducaTexto, WHATSAPP_URL: whatsapp, TELEFONO: tel ? `+${tel}` : "su número" }, true),
          text: rellenar(ENVIADA.texto, { ...vars, NOMBRE: limpio(s(fila.Nombre)) || "El cliente", CADUCA: fechas.caducaTexto, WHATSAPP_URL: whatsapp }, false),
          tags: { tipo: "enviada" },
        },
      }),
    );

    // 24 h: recordatorio si nadie ha movido la fila
    await ctx.wait("wait-before-reminder", RECORDAR);
    const aMitad = await ctx.step("find-record-at-24h", async () =>
      sdk.runAction({ appKey: AIRTABLE, actionType: "read", actionKey: "findRecordById", connection: AIRTABLE_CONNECTION, inputs: { applicationId: BASE_ID, tableName: TABLE_ID, recordId: id } }),
    );
    const filaMitad = (aMitad.data[0] ?? {}) as Record<string, unknown>;
    if (campo(filaMitad, "Estado") === "Enviada" && !campo(filaMitad, "Recordatorio enviado")) {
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
        sdk.runAction({ appKey: AIRTABLE, actionType: "write", actionKey: "updateRecord", connection: AIRTABLE_CONNECTION, inputs: { applicationId: BASE_ID, tableName: TABLE_ID, rowId: id, [F_RECORDATORIO]: recordadoEn } }),
      );
    }

    // 48 h: se borra la maqueta salvo que Juan la haya pasado a Cambios o Cliente
    await ctx.wait("wait-until-expiry", VIDA - RECORDAR);
    const alFinal = await ctx.step("find-record-at-48h", async () =>
      sdk.runAction({ appKey: AIRTABLE, actionType: "read", actionKey: "findRecordById", connection: AIRTABLE_CONNECTION, inputs: { applicationId: BASE_ID, tableName: TABLE_ID, recordId: id } }),
    );
    const estadoFinal = campo((alFinal.data[0] ?? {}) as Record<string, unknown>, "Estado");
    const seQueda = estadoFinal === "Cambios" || estadoFinal === "Cliente";

    if (token && seQueda) {
      await ctx.step("keep-maqueta-alive", async () =>
        sdk.runAction({
          appKey: GITHUB, actionType: "write", actionKey: "create_file", connection: GITHUB_CONNECTION,
          inputs: { repo: REPO, path: `maquetas/${token}/mantener.json`, message: `Se mantiene: ${vars.NEGOCIO}`, content: JSON.stringify({ estado: estadoFinal }) },
        }),
      );
      return { enviado: true, borrada: false, estado: estadoFinal };
    }
    if (token) {
      await ctx.step("delete-maqueta", async () =>
        sdk.runAction({
          appKey: GITHUB, actionType: "write", actionKey: "create_file", connection: GITHUB_CONNECTION,
          inputs: { repo: REPO, path: `maquetas-borrar/${token}.json`, message: `Caducada: ${vars.NEGOCIO}`, content: JSON.stringify({ negocio: vars.NEGOCIO }) },
        }),
      );
    }
    if (estadoFinal === "Enviada") {
      await ctx.step("mark-propuesta-expired", async () =>
        sdk.runAction({ appKey: AIRTABLE, actionType: "write", actionKey: "updateRecord", connection: AIRTABLE_CONNECTION, inputs: { applicationId: BASE_ID, tableName: TABLE_ID, rowId: id, [F_ESTADO]: "Caducada" } }),
      );
    }
    return { enviado: true, borrada: Boolean(token), estado: estadoFinal === "Enviada" ? "Caducada" : estadoFinal };
  },
});

export default workflow;
