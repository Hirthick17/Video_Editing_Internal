// BrandReveal: brand-colour flood from centre → transparent wordmark → tagline opens underneath.
// Logo + tagline are ONE flex column centred on the canvas, so the block is exactly centred at every frame
// (the tagline's height grows from 0; no fixed offsets). wordmarkId = tight-cropped transparent PNG.
import React from "react";
import { AbsoluteFill, Img, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
const inOut = Easing.bezier(0.65, 0, 0.35, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

export default function BrandReveal({ item }) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const dur = durationInFrames / fps;
  const p = item.props || {};
  const brand = p.brandColor || "#9333FF";
  const words = String(p.tagline ?? "Your whole PG. One app.").split(/\s+/);
  const boldFrom = Number(p.accentFromWord ?? 3);
  const logoW = Number(p.logoWidth ?? 1060);
  const ratio = Number(p.logoRatio ?? 1796 / 492);
  const flood = interpolate(t, [0, 0.5], [0, 1], { ...clamp, easing: outExpo });
  const logoIn = interpolate(t, [0.25, 0.85], [0, 1], { ...clamp, easing: outExpo });
  const unfold = interpolate(t, [1.5, 2.1], [0, 1], { ...clamp, easing: inOut });
  const ex = interpolate(t, [dur - 0.2, dur], [0, 1], clamp);
  const w = logoW * (1 - unfold * 0.18);
  const r = flood * 1300;
  return (
    <AbsoluteFill style={{ backgroundColor: "#07040C", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 960 - r, top: 540 - r, width: 2 * r, height: 2 * r, borderRadius: "50%", backgroundColor: brand }} />
      <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: 1 - ex, filter: `blur(${ex * 10}px)` }}>
        <div style={{ width: w, height: w / ratio, opacity: logoIn, transform: `scale(${1.18 - 0.18 * logoIn})`, filter: `blur(${(1 - logoIn) * 12}px)` }}>
          {p.wordmarkId ? <Img src={p.wordmarkId} style={{ width: w, height: w / ratio }} /> : null}
        </div>
        <div style={{ height: unfold * 170, display: "flex", alignItems: "flex-end", justifyContent: "center", gap: 26,
          fontFamily: '"Inter", sans-serif', fontSize: 96, lineHeight: "110px", letterSpacing: "-0.04em", color: "#FFFFFF", whiteSpace: "nowrap" }}>
          {words.map((x, i) => {
            const a = interpolate(t, [1.9 + i * 0.1, 2.3 + i * 0.1], [0, 1], { ...clamp, easing: outExpo });
            return (
              <span key={i} style={{ fontWeight: i >= boldFrom ? 800 : 400, opacity: a, transform: `translateY(${(1 - a) * 40}px)`, filter: `blur(${(1 - a) * 8}px)` }}>{x}</span>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
