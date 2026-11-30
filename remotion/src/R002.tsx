import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Bg, Browser, C, Captions, Center, Chip, CommentBox, EndTag, FontFaces, Headline, In, Logo, Mark, Progress, Scene, SearchBar, Seg } from "./kit";

// Tiempos sacados de los silencios de la voz de Marta
export const SEGS: Seg[] = [
  { t0: 0.0, t1: 2.63, text: "¿Sabes cuál es el error más caro en Google Ads?" },
  { t0: 3.41, t1: 4.58, text: "Mandar a la gente…" },
  { t0: 4.8, t1: 5.99, text: "a tu página de inicio." },
  { t0: 6.53, t1: 7.03, text: "Imagina:" },
  { t0: 7.46, t1: 9.86, text: "alguien busca «reparar persiana en Córdoba»," },
  { t0: 10.24, t1: 11.04, text: "llega a tu home…" },
  { t0: 11.49, t1: 11.89, text: "y se va." },
  { t0: 12.52, t1: 13.36, text: "El truco es fácil:" },
  { t0: 13.89, t1: 17.43, text: "cada anuncio, a una página que hable EXACTAMENTE de eso." },
  { t0: 17.96, t1: 21.7, text: "Solo con este cambio, lo que pagas por cada cliente puede bajar mucho." },
  { t0: 22.2, t1: 23.04, text: "¿Lo estabas haciendo?" },
  { t0: 23.55, t1: 23.89, text: "Te leo." },
];
export const CUTS = [3.3, 6.4, 12.3, 17.8, 22.1];
export const DURATION = 24.6;

const Home: React.FC<{ landing?: boolean }> = ({ landing }) => (
  <Browser url={landing ? "tunegocio.com/reparar-persianas" : "tunegocio.com"}>
    <div style={{ margin: 40, height: 280, background: "#e8ecf2", borderRadius: 26, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
      <div style={{ fontFamily: "InterX", fontSize: landing ? 54 : 66, color: C.dark }}>{landing ? "Reparación de persianas" : "Bienvenidos"}</div>
      <div style={{ fontFamily: "InterM", fontSize: 34, color: "#646a74", marginTop: 12 }}>{landing ? "En Córdoba · Hoy mismo" : "Somos tu empresa de confianza"}</div>
    </div>
    <div style={{ display: "flex", gap: 20, margin: "0 40px" }}>
      {[0, 1, 2].map((i) => <div key={i} style={{ flex: 1, height: 180, background: "#f0f2f6", borderRadius: 20 }} />)}
    </div>
    {landing ? (
      <div style={{ margin: "50px auto 0", width: 600, height: 110, borderRadius: 55, background: C.lime, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "InterB", fontSize: 44, color: C.dark }}>Pedir presupuesto</div>
    ) : (
      <div style={{ margin: "40px" }}>{[820, 660, 500].map((w) => <div key={w} style={{ width: w, height: 30, background: "#f0f2f6", borderRadius: 10, marginBottom: 20 }} />)}</div>
    )}
  </Browser>
);

const Bars: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const a = interpolate(t, [at, at + 0.5], [0, 560], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bGrow = interpolate(t, [at + 0.2, at + 0.7], [0, 560], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bDrop = interpolate(t, [at + 1.2, at + 2.2], [0, 360], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const b = Math.max(0, bGrow - bDrop);
  return (
    <div style={{ display: "flex", alignItems: "flex-end", gap: 120, height: 600 }}>
      {[{ h: a, c: "#5a606e", l: "Home" }, { h: b, c: C.lime, l: "Página a medida" }].map((x) => (
        <div key={x.l} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 24 }}>
          <div style={{ width: 230, height: x.h, background: x.c, borderRadius: 28 }} />
          <div style={{ fontFamily: "InterB", fontSize: 42, color: x.l === "Home" ? C.muted : C.ink }}>{x.l}</div>
        </div>
      ))}
    </div>
  );
};

export const R002: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill>
      <FontFaces />
      <Bg />
      <Logo />

      <Scene from={0} to={3.3}>
        <Center y={560}><In at={0} kind="pop"><Chip icon="googleads.svg" label="Google Ads" /></In></Center>
        <Center y={940}><Headline at={0.3} text="El error *más caro* en Google Ads" size={118} /></Center>
      </Scene>

      <Scene from={3.3} to={6.4}>
        <Center y={430}><Headline at={3.35} text="Mandar a la gente a tu *página de inicio*" size={96} /></Center>
        <Center y={930}><In at={4.6}><div style={{ transform: "scale(.82)" }}><Home /></div></In></Center>
      </Scene>

      <Scene from={6.4} to={12.3}>
        <Center y={420}><In at={6.45}><SearchBar text="reparar persiana en Córdoba" at={7.4} dur={2.0} /></In></Center>
        <Center y={930}><In at={10.1} kind="pop"><div style={{ transform: "scale(.74)" }}><Home /></div></In></Center>
        <Center y={930}><In at={11.45} kind="pop"><Mark ok={false} size={190} /></In></Center>
      </Scene>

      <Scene from={12.3} to={17.8}>
        <Center y={330}><Headline at={12.4} text="El truco:" size={90} color={C.muted} /></Center>
        <Center y={510}><Headline at={13.9} text="cada anuncio → una página que hable *EXACTAMENTE* de eso" size={72} /></Center>
        <Center y={1000}><In at={14.3}><div style={{ transform: "scale(.74)" }}><Home landing /></div></In></Center>
        <div style={{ position: "absolute", left: 760, top: 1160 }}><In at={16.0} kind="pop"><Mark ok size={150} /></In></div>
      </Scene>

      <Scene from={17.8} to={22.1}>
        <Center y={360}><Headline at={17.9} text="Lo que pagas por cada cliente…" size={84} /></Center>
        <Center y={560}><Headline at={19.4} text="*puede bajar mucho*" size={100} /></Center>
        <Center y={1060}><Bars at={18.0} /></Center>
      </Scene>

      <Scene from={22.1} to={DURATION}>
        <Center y={640}><Headline at={22.15} text="¿Lo estabas *haciendo?*" size={118} /></Center>
        <Center y={1010}><In at={23.4}><CommentBox text="Te leo en comentarios…" /></In></Center>
      </Scene>

      <Captions segs={SEGS} y={1440} />
      <EndTag at={22.6} />
      <Progress />

      <Audio src={staticFile("audio/R002-ads-marta.mp3")} />
      <Audio src={staticFile("audio/musica.mp3")} volume={(f) => interpolate(f, [0, 20, DURATION * fps - 45, DURATION * fps], [0, 0.12, 0.12, 0], { extrapolateRight: "clamp" })} />
      {CUTS.map((c) => (
        <Sequence key={c} from={Math.round((c - 0.12) * fps)} durationInFrames={30}><Audio src={staticFile("audio/whoosh.wav")} volume={0.8} /></Sequence>
      ))}
      {[11.45, 16.0].map((c) => (
        <Sequence key={c} from={Math.round(c * fps)} durationInFrames={20}><Audio src={staticFile("audio/click.wav")} volume={0.7} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
