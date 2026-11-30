import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Bg, C, Captions, Center, CommentBox, EndTag, FontFaces, Headline, In, Logo, Progress, Scene, Seg } from "./kit";

// Tiempos sacados de los silencios de la voz de Marta (R005-noticia-marta.mp3)
export const SEGS: Seg[] = [
  { t0: 0.0, t1: 2.47, text: "¿Te han dicho que en enero tienes que tener Verifactu?" },
  { t0: 2.82, t1: 4.22, text: "¡Ojo, que ha cambiado!" },
  { t0: 4.68, t1: 6.51, text: "Hacienda ha anunciado que lo retrasa…" },
  { t0: 6.82, t1: 8.71, text: "hasta octubre de 2028," },
  { t0: 9.02, t1: 10.86, text: "para la mayoría de empresas y autónomos." },
  { t0: 11.3, t1: 11.67, text: "¿Por qué?" },
  { t0: 12.29, t1: 14.14, text: "Para juntarlo con la factura electrónica." },
  { t0: 14.59, t1: 15.0, text: "Eso sí:" },
  { t0: 15.49, t1: 17.05, text: "todavía tiene que salir en el BOE…" },
  { t0: 17.33, t1: 19.45, text: "así que no lo dejes para el último día." },
  { t0: 20.1, t1: 22.09, text: "¿Tu programa de facturas ya está preparado?" },
  { t0: 22.64, t1: 23.25, text: "¡Te leo!" },
];
export const CUTS = [4.5, 11.1, 14.4, 19.85];
export const DURATION = 23.9;

const Badge: React.FC = () => {
  const f = useCurrentFrame();
  const on = Math.floor(f / 15) % 2 === 0;
  return (
    <div style={{ position: "absolute", right: 70, top: 86, display: "flex", alignItems: "center", gap: 16, background: C.red, borderRadius: 999, padding: "16px 36px" }}>
      <div style={{ width: 24, height: 24, borderRadius: 12, background: "#fff", opacity: on ? 1 : 0.35 }} />
      <span style={{ fontFamily: "InterX", fontSize: 44, color: "#fff", letterSpacing: 2 }}>NOTICIA</span>
    </div>
  );
};

const Stamp: React.FC<{ at: number; text: string; color?: string }> = ({ at, text, color = C.lime }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at * fps) return null;
  const s = spring({ frame: f - at * fps, fps, config: { damping: 9, stiffness: 200 } });
  return (
    <div style={{ transform: `rotate(-6deg) scale(${1.6 - 0.6 * s})`, opacity: Math.min(1, s * 1.5), border: `10px solid ${color}`, borderRadius: 30, padding: "18px 50px", fontFamily: "Anton", fontSize: 120, color, letterSpacing: 2 }}>{text}</div>
  );
};

/** Hoja de calendario */
const Cal: React.FC<{ month: string; year: string; tone: "old" | "new" }> = ({ month, year, tone }) => (
  <div style={{ width: 380, borderRadius: 36, overflow: "hidden", background: "#fff", boxShadow: "0 24px 50px rgba(0,0,0,.45)" }}>
    <div style={{ height: 100, background: tone === "new" ? C.lime : "#8a909c", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "InterX", fontSize: 54, color: C.dark }}>{month}</div>
    <div style={{ height: 230, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Anton", fontSize: 150, color: C.dark }}>{year}</div>
  </div>
);

const Cross: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(f, [at * fps, at * fps + 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <svg width={420} height={380} style={{ position: "absolute", left: -20, top: -25 }}>
      <line x1={20} y1={20} x2={20 + 380 * p} y2={20 + 340 * p} stroke={C.red} strokeWidth={26} strokeLinecap="round" />
    </svg>
  );
};

const Tag: React.FC<{ label: string; color: string }> = ({ label, color }) => (
  <div style={{ background: color, borderRadius: 999, padding: "24px 50px", fontFamily: "InterB", fontSize: 56, color: C.dark, boxShadow: "0 18px 40px rgba(0,0,0,.35)" }}>{label}</div>
);

const Merge: React.FC<{ at: number }> = ({ at }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 26 }}>
    <Tag label="Verifactu" color="#fff" />
    <div style={{ fontFamily: "InterX", fontSize: 80, color: C.muted, lineHeight: 1 }}>+</div>
    <In at={at - 0.4}><Tag label="Factura electrónica" color="#fff" /></In>
    <In at={at + 0.6} kind="pop"><div style={{ marginTop: 30 }}><Tag label="= Misma fecha: octubre 2028" color={C.lime} /></div></In>
  </div>
);

const Warn: React.FC = () => (
  <div style={{ width: 900, display: "flex", alignItems: "center", gap: 36, background: "rgba(255,90,90,.14)", border: `4px solid ${C.red}`, borderRadius: 40, padding: "40px 50px" }}>
    <div style={{ width: 110, height: 110, borderRadius: 55, background: C.red, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "InterX", fontSize: 80, color: "#fff" }}>!</div>
    <div>
      <div style={{ fontFamily: "InterX", fontSize: 58, color: C.ink }}>Aún no está en el BOE</div>
      <div style={{ fontFamily: "InterM", fontSize: 38, color: C.muted, marginTop: 8 }}>Es un anuncio de Hacienda</div>
    </div>
  </div>
);

export const R005: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill>
      <FontFaces />
      <Bg />
      <Logo />
      <Badge />

      <Scene from={0} to={4.5}>
        <Center y={480}><Headline at={0.05} text="¿Verifactu en *enero*?" size={124} /></Center>
        <Center y={900}><Stamp at={2.85} text="HA CAMBIADO" /></Center>
      </Scene>

      <Scene from={4.5} to={11.1}>
        <Center y={330}><Headline at={4.6} text="Hacienda lo *retrasa*" size={112} /></Center>
        <div style={{ position: "absolute", left: 90, top: 520 }}>
          <In at={4.9}><div style={{ position: "relative" }}><Cal month="Enero" year="2027" tone="old" /><Cross at={6.6} /></div></In>
        </div>
        <div style={{ position: "absolute", right: 90, top: 520 }}>
          <In at={6.85} kind="pop"><Cal month="Octubre" year="2028" tone="new" /></In>
        </div>
        <Center y={1010}><In at={9.0}><div style={{ fontFamily: "InterB", fontSize: 50, color: C.ink, textAlign: "center" }}>Para la mayoría de<br />empresas y autónomos</div></In></Center>
        <Center y={1215}><In at={5.2}><div style={{ fontFamily: "InterM", fontSize: 30, color: C.muted }}>Fuente: nota informativa del Ministerio de Hacienda · 5/10/2026</div></In></Center>
      </Scene>

      <Scene from={11.1} to={14.4}>
        <Center y={330}><Headline at={11.2} text="¿Por *qué*?" size={130} /></Center>
        <Center y={820}><In at={11.8}><Merge at={12.6} /></In></Center>
      </Scene>

      <Scene from={14.4} to={19.85}>
        <Center y={360}><Headline at={14.5} text="Eso *sí*…" size={130} /></Center>
        <Center y={700}><In at={15.4} kind="pop"><Warn /></In></Center>
        <Center y={1020}><Headline at={17.35} text="No lo dejes para el *último día*" size={78} /></Center>
      </Scene>

      <Scene from={19.85} to={DURATION}>
        <Center y={560}><Headline at={19.95} text="¿Tu programa de facturas está *preparado*?" size={96} /></Center>
        <Center y={1000}><In at={22.4}><CommentBox text="Te leo en comentarios…" /></In></Center>
      </Scene>

      <Captions segs={SEGS} y={1440} />
      <EndTag at={22.7} />
      <Progress />

      <Audio src={staticFile("audio/R005-noticia-marta.mp3")} />
      <Audio src={staticFile("audio/musica.mp3")} volume={(f) => interpolate(f, [0, 20, DURATION * fps - 45, DURATION * fps], [0, 0.11, 0.11, 0], { extrapolateRight: "clamp" })} />
      {CUTS.map((c) => (
        <Sequence key={c} from={Math.round((c - 0.12) * fps)} durationInFrames={30}><Audio src={staticFile("audio/whoosh.wav")} volume={0.8} /></Sequence>
      ))}
      {[2.85, 6.6, 6.85, 15.4].map((c) => (
        <Sequence key={c} from={Math.round(c * fps)} durationInFrames={20}><Audio src={staticFile("audio/click.wav")} volume={0.7} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
