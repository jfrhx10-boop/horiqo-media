import React from "react";
import {
  AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing,
} from "remotion";

export const C = {
  bg: "#0f1114", ink: "#ffffff", muted: "#a0a6b2", lime: "#c6f432", blue: "#2563eb",
  dark: "#16181d", red: "#ff5a5a", green: "#22c55e",
};

export const FontFaces: React.FC = () => (
  <style>{`
    @font-face{font-family:'InterX';src:url(${staticFile("fonts/InterDisplay-ExtraBold.otf")});}
    @font-face{font-family:'InterB';src:url(${staticFile("fonts/InterDisplay-Bold.otf")});}
    @font-face{font-family:'InterS';src:url(${staticFile("fonts/Inter-SemiBold.otf")});}
    @font-face{font-family:'InterM';src:url(${staticFile("fonts/Inter-Medium.otf")});}
    @font-face{font-family:'Anton';src:url(${staticFile("fonts/anton-latin-400-normal.woff")});}
  `}</style>
);

/** Fondo de marca: degradado azul arriba, toque lima abajo, rejilla de puntos que se desplaza despacio */
export const Bg: React.FC = () => {
  const f = useCurrentFrame();
  const drift = (f * 0.4) % 60;
  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 85% 12%, rgba(37,99,235,.42), transparent 55%)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 8% 92%, rgba(198,244,50,.14), transparent 50%)" }} />
      <AbsoluteFill style={{
        backgroundImage: "radial-gradient(rgba(255,255,255,.09) 1.6px, transparent 1.6px)",
        backgroundSize: "60px 60px", backgroundPosition: `0 ${drift}px`,
      }} />
    </AbsoluteFill>
  );
};

export const Logo: React.FC = () => (
  <div style={{ position: "absolute", left: 70, top: 80, display: "flex", alignItems: "center", gap: 20 }}>
    <Img src={staticFile("icons/horiqo.svg")} style={{ width: 84, height: 84 }} />
    <span style={{ fontFamily: "InterB", fontSize: 58, color: C.ink }}>horiqo</span>
  </div>
);

export const Progress: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <div style={{ position: "absolute", left: 70, right: 70, bottom: 64, height: 8, borderRadius: 4, background: "rgba(255,255,255,.16)" }}>
      <div style={{ width: `${(f / durationInFrames) * 100}%`, height: "100%", borderRadius: 4, background: C.lime }} />
    </div>
  );
};

/** Entrada con muelle. kind: up | pop | left */
export const In: React.FC<{ at: number; kind?: "up" | "pop" | "left"; out?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, kind = "up", out, children, style }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - at * fps, fps, config: { damping: 14, stiffness: 140, mass: 0.7 } });
  let o = interpolate(f, [at * fps, at * fps + 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (out !== undefined) o *= interpolate(f, [out * fps, out * fps + 8], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const t = kind === "pop" ? `scale(${0.55 + 0.45 * s})` : kind === "left" ? `translateX(${(1 - s) * -140}px)` : `translateY(${(1 - s) * 80}px)`;
  return <div style={{ opacity: o, transform: t, ...style }}>{children}</div>;
};

/** Titular con *palabras* resaltadas en lima; las palabras entran una a una */
export const Headline: React.FC<{ text: string; at: number; size?: number; color?: string; hl?: string; font?: string; stagger?: number }> = ({ text, at, size = 104, color = C.ink, hl = C.lime, font = "InterX", stagger = 0.05 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  let on = false;
  const words = text.split(" ").map((w) => {
    const startOn = w.startsWith("*");
    if (startOn) on = true;
    const isHl = on;
    if (w.endsWith("*") || w.endsWith("*?") || w.endsWith("*.") || w.endsWith("*,")) on = false;
    return { w: w.replace(/\*/g, ""), hl: isHl };
  });
  return (
    <div style={{ fontFamily: font, fontSize: size, lineHeight: 1.12, color, textAlign: "center", padding: "0 70px", letterSpacing: -1 }}>
      {words.map((x, i) => {
        const s = spring({ frame: f - (at + i * stagger) * fps, fps, config: { damping: 15, stiffness: 160 } });
        const o = interpolate(s, [0, 0.4], [0, 1], { extrapolateRight: "clamp" });
        return (
          <span key={i} style={{ display: "inline-block", opacity: o, transform: `translateY(${(1 - s) * 40}px)`, color: x.hl ? hl : color, marginRight: "0.25em" }}>
            {x.w}
          </span>
        );
      })}
    </div>
  );
};

/** Subtítulos palabra a palabra (estilo TikTok) */
export type Seg = { t0: number; t1: number; text: string };
export const Captions: React.FC<{ segs: Seg[]; y?: number }> = ({ segs, y = 1540 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const seg = segs.find((s) => t >= s.t0 - 0.05 && t < s.t1 + 0.25);
  if (!seg) return null;
  const words = seg.text.split(" ");
  const total = words.reduce((a, w) => a + w.length + 1, 0);
  let acc = 0;
  const timed = words.map((w) => {
    const a = seg.t0 + ((seg.t1 - seg.t0) * acc) / total;
    acc += w.length + 1;
    return { w, a };
  });
  return (
    <div style={{ position: "absolute", top: y, left: 60, right: 60, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "4px 16px" }}>
      {timed.map((x, i) => {
        const active = t >= x.a;
        const cur = i === timed.findLastIndex((z) => t >= z.a);
        const s = spring({ frame: f - x.a * fps, fps, config: { damping: 12, stiffness: 220 } });
        return (
          <span key={i} style={{
            fontFamily: "InterX", fontSize: 58, textTransform: "uppercase",
            color: cur ? C.dark : active ? C.ink : "rgba(255,255,255,.35)",
            background: cur ? C.lime : "transparent", borderRadius: 14, padding: "2px 12px",
            transform: cur ? `scale(${0.9 + 0.1 * s})` : "none",
            textShadow: cur ? "none" : "0 4px 14px rgba(0,0,0,.6)",
          }}>{x.w}</span>
        );
      })}
    </div>
  );
};

export const Chip: React.FC<{ icon: string; label: string }> = ({ icon, label }) => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 26, background: "#fff", borderRadius: 999, padding: "26px 52px 26px 36px", boxShadow: "0 18px 40px rgba(0,0,0,.35)" }}>
    <Img src={staticFile(`icons/${icon}`)} style={{ width: 96, height: 96 }} />
    <span style={{ fontFamily: "InterB", fontSize: 58, color: C.dark }}>{label}</span>
  </div>
);

export const Pill: React.FC<{ label: string; bg?: string; color?: string }> = ({ label, bg = C.lime, color = C.dark }) => (
  <div style={{ display: "inline-block", background: bg, color, fontFamily: "InterB", fontSize: 60, borderRadius: 999, padding: "26px 60px", boxShadow: "0 18px 40px rgba(0,0,0,.35)" }}>{label}</div>
);

export const Mark: React.FC<{ ok: boolean; size?: number }> = ({ ok, size = 140 }) => (
  <div style={{ width: size, height: size, borderRadius: "50%", background: ok ? C.green : C.red, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 14px 30px rgba(0,0,0,.35)" }}>
    <svg width={size * 0.55} height={size * 0.55} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round">
      {ok ? <path d="M4 12.5l5 5L20 6.5" /> : <path d="M6 6l12 12M18 6L6 18" />}
    </svg>
  </div>
);

/** Ventana de navegador (maqueta) */
export const Browser: React.FC<{ url: string; w?: number; h?: number; children?: React.ReactNode }> = ({ url, w = 900, h = 880, children }) => (
  <div style={{ width: w, height: h, background: "#fff", borderRadius: 34, overflow: "hidden", boxShadow: "0 30px 60px rgba(0,0,0,.45)", position: "relative" }}>
    <div style={{ height: 80, background: "#eef0f4", display: "flex", alignItems: "center", gap: 14, padding: "0 28px" }}>
      {["#ff5f57", "#febc2e", "#28c840"].map((c) => <div key={c} style={{ width: 22, height: 22, borderRadius: 11, background: c }} />)}
      <div style={{ flex: 1, marginLeft: 20, background: "#fff", borderRadius: 22, height: 44, display: "flex", alignItems: "center", padding: "0 24px", fontFamily: "InterM", fontSize: 30, color: "#3c4048" }}>{url}</div>
    </div>
    {children}
    <div style={{ position: "absolute", right: 22, bottom: 20, background: "#f5f6f8", borderRadius: 20, padding: "8px 22px", fontFamily: "InterM", fontSize: 24, color: "#8c929c" }}>Recreación</div>
  </div>
);

export const SearchBar: React.FC<{ text: string; at: number; dur?: number }> = ({ text, at, dur = 1.4 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const n = Math.floor(interpolate(f, [at * fps, (at + dur) * fps], [0, text.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const blink = Math.floor(f / 15) % 2 === 0;
  return (
    <div style={{ width: 900, height: 140, background: "#fff", borderRadius: 70, display: "flex", alignItems: "center", padding: "0 46px", gap: 30, boxShadow: "0 20px 44px rgba(0,0,0,.4)" }}>
      <Img src={staticFile("icons/google-color.svg")} style={{ width: 64, height: 64 }} />
      <span style={{ fontFamily: "InterM", fontSize: 48, color: C.dark }}>{text.slice(0, n)}</span>
      <span style={{ width: 4, height: 60, background: blink ? C.blue : "transparent", marginLeft: -24 }} />
    </div>
  );
};

export const CommentBox: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ width: 880, height: 130, background: "#fff", borderRadius: 65, display: "flex", alignItems: "center", padding: "0 30px", gap: 24, boxShadow: "0 18px 40px rgba(0,0,0,.35)" }}>
    <div style={{ width: 80, height: 80, borderRadius: 40, background: C.lime }} />
    <span style={{ flex: 1, fontFamily: "InterM", fontSize: 42, color: "#6e7480" }}>{text}</span>
    <span style={{ fontFamily: "InterB", fontSize: 36, color: C.blue }}>Publicar</span>
  </div>
);

export const EndTag: React.FC<{ at: number }> = ({ at }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: 1640, textAlign: "center" }}>
    <In at={at}>
      <div style={{ fontFamily: "InterB", fontSize: 46, color: C.ink }}>Automatiza. Aparece. <span style={{ color: C.lime }}>Crece.</span></div>
      <div style={{ fontFamily: "InterS", fontSize: 36, color: C.muted, marginTop: 10 }}>horiqo.com</div>
    </In>
  </div>
);

/** Escena con zoom lento continuo y entrada en latigazo */
export const Scene: React.FC<{ from: number; to: number; children: React.ReactNode }> = ({ from, to, children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const lt = f - from * fps;
  const d = (to - from) * fps;
  if (lt < 0 || lt >= d) return null;
  const zoom = 1 + 0.04 * (lt / d);
  const whip = interpolate(lt, [0, 7], [260, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const o = interpolate(lt, [0, 5], [0, 1], { extrapolateRight: "clamp" });
  const flash = interpolate(lt, [0, 3], [0.35, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ transform: `translateX(${whip}px) scale(${zoom})`, opacity: o }}>{children}</AbsoluteFill>
      {from > 0 && <AbsoluteFill style={{ background: "#fff", opacity: flash }} />}
    </AbsoluteFill>
  );
};

export const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", flexDirection: "column", alignItems: "center", transform: "translateY(-50%)" }}>{children}</div>
);
