import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Bg, C, Captions, Center, Pill, EndTag, FontFaces, Headline, In, Logo, Mark, Progress, Scene, Seg } from "./kit";

// Tiempos sacados de los silencios de la voz de Marta (R004-web-marta.mp3)
export const SEGS: Seg[] = [
  { t0: 0.0, t1: 0.98, text: "¡Haz esta prueba ahora mismo!" },
  { t0: 1.49, t1: 2.64, text: "Abre tu web en el móvil…" },
  { t0: 3.02, t1: 3.88, text: "y cuenta conmigo." },
  { t0: 4.42, t1: 4.86, text: "Uno…" },
  { t0: 5.31, t1: 5.97, text: "dos…" },
  { t0: 6.43, t1: 6.87, text: "tres." },
  { t0: 7.45, t1: 9.08, text: "Si a los tres segundos no se ve," },
  { t0: 9.33, t1: 11.4, text: "¡estás perdiendo visitas antes de que lleguen!" },
  { t0: 11.93, t1: 13.19, text: "¿Y qué es lo que más la frena?" },
  { t0: 13.63, t1: 16.06, text: "Imágenes ENORMES, un montón de plugins…" },
  { t0: 16.33, t1: 17.27, text: "y un hosting barato." },
  { t0: 17.7, t1: 19.22, text: "¡Pásaselo a quien te lleva la web!" },
];
export const CUTS = [4.2, 7.3, 11.75, 17.55];
export const DURATION = 19.9;

/** Móvil con la web cargando: barra de carga que avanza y no termina */
const Phone: React.FC<{ at: number; done?: boolean }> = ({ at, done }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const p = interpolate(t, [at, at + 3.2], [0.05, 0.42], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const spin = (f * 12) % 360;
  return (
    <div style={{ width: 430, height: 860, borderRadius: 64, background: "#1c1f26", padding: 18, boxShadow: "0 30px 60px rgba(0,0,0,.5)", position: "relative" }}>
      <div style={{ width: "100%", height: "100%", borderRadius: 48, background: "#fff", overflow: "hidden", position: "relative" }}>
        <div style={{ height: 70, background: "#eef0f4", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "InterM", fontSize: 26, color: "#3c4048" }}>tunegocio.com</div>
        <div style={{ height: 8, background: "#e3e6eb" }}><div style={{ width: `${p * 100}%`, height: "100%", background: C.blue }} /></div>
        {done ? null : (
          <div style={{ position: "absolute", left: 0, right: 0, top: 330, display: "flex", justifyContent: "center" }}>
            <div style={{ width: 120, height: 120, borderRadius: 60, border: "12px solid #e3e6eb", borderTopColor: C.blue, transform: `rotate(${spin}deg)` }} />
          </div>
        )}
        <div style={{ position: "absolute", left: 40, right: 40, bottom: 60 }}>
          {[300, 260, 200].map((w) => <div key={w} style={{ width: w, height: 22, background: "#f0f2f6", borderRadius: 8, marginBottom: 16 }} />)}
        </div>
      </div>
    </div>
  );
};

/** Número grande del conteo */
const Count: React.FC<{ n: string; at: number; end: number }> = ({ n, at, end }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  if (t < at || t >= end) return null;
  const s = spring({ frame: f - at * fps, fps, config: { damping: 10, stiffness: 180 } });
  return (
    <div style={{ fontFamily: "Anton", fontSize: 360, color: C.lime, transform: `scale(${0.6 + 0.4 * s})`, lineHeight: 1, textShadow: "0 18px 40px rgba(0,0,0,.5)" }}>{n}</div>
  );
};

/** Visitas que se van */
const Leak: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const v = Math.round(interpolate(t, [at, at + 2.2], [100, 47], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
      <div style={{ fontFamily: "InterB", fontSize: 46, color: C.muted }}>Visitas que llegan a ver tu web</div>
      <div style={{ fontFamily: "Anton", fontSize: 260, color: v < 100 ? C.red : C.ink, lineHeight: 1.05 }}>{v}%</div>
    </div>
  );
};

const Item: React.FC<{ label: string; at: number }> = ({ label, at }) => (
  <In at={at} kind="left">
    <div style={{ display: "flex", alignItems: "center", gap: 34, width: 860, background: "rgba(255,255,255,.07)", border: "2px solid rgba(255,255,255,.12)", borderRadius: 34, padding: "30px 40px" }}>
      <Mark ok={false} size={96} />
      <span style={{ fontFamily: "InterB", fontSize: 62, color: C.ink }}>{label}</span>
    </div>
  </In>
);

export const R004: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill>
      <FontFaces />
      <Bg />
      <Logo />

      <Scene from={0} to={4.2}>
        <Center y={330}><Headline at={0.05} text="Haz esta *prueba* ahora mismo" size={100} /></Center>
        <Center y={900}><In at={1.5} kind="pop"><Phone at={1.6} /></In></Center>
      </Scene>

      <Scene from={4.2} to={7.3}>
        <div style={{ position: "absolute", left: 70, top: 470 }}><div style={{ transform: "scale(.78)", transformOrigin: "top left" }}><Phone at={1.6} /></div></div>
        <div style={{ position: "absolute", left: 470, right: 40, top: 560, display: "flex", justifyContent: "center" }}>
          <Count n="1" at={4.42} end={5.31} />
          <Count n="2" at={5.31} end={6.43} />
          <Count n="3" at={6.43} end={7.3} />
        </div>
      </Scene>

      <Scene from={7.3} to={11.75}>
        <Center y={360}><Headline at={7.4} text="Si a los *3 segundos* no se ve…" size={92} /></Center>
        <Center y={850}><In at={9.2}><Leak at={9.4} /></In></Center>
      </Scene>

      <Scene from={11.75} to={17.55}>
        <Center y={330}><Headline at={11.85} text="¿Qué la *frena*?" size={120} /></Center>
        <Center y={620}><Item label="Imágenes enormes" at={13.6} /></Center>
        <Center y={830}><Item label="Demasiados plugins" at={14.9} /></Center>
        <Center y={1040}><Item label="Un hosting barato" at={16.3} /></Center>
      </Scene>

      <Scene from={17.55} to={DURATION}>
        <Center y={520}><Headline at={17.65} text="Pásaselo a quien te lleva *la web*" size={104} /></Center>
        <Center y={900}><In at={18.2} kind="pop"><Pill label="Envíaselo ↗" /></In></Center>
      </Scene>

      <Captions segs={SEGS} y={1440} />
      <EndTag at={18.4} />
      <Progress />

      <Audio src={staticFile("audio/R004-web-marta.mp3")} />
      <Audio src={staticFile("audio/musica.mp3")} volume={(f) => interpolate(f, [0, 20, DURATION * fps - 45, DURATION * fps], [0, 0.12, 0.12, 0], { extrapolateRight: "clamp" })} />
      {CUTS.map((c) => (
        <Sequence key={c} from={Math.round((c - 0.12) * fps)} durationInFrames={30}><Audio src={staticFile("audio/whoosh.wav")} volume={0.8} /></Sequence>
      ))}
      {[4.42, 5.31, 6.43, 13.6, 14.9, 16.3].map((c) => (
        <Sequence key={c} from={Math.round(c * fps)} durationInFrames={20}><Audio src={staticFile("audio/click.wav")} volume={0.7} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
