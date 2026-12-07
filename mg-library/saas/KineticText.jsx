// KineticText: one phrase, words build one at a time (SaaS hype style). Inter only.
// Markup in `text`: **word** = 800 white, [[word]] = 800 accent, __word__ = 300 light, plain = 500.
// Time-based (seconds), fps-independent. Transparent unless `background` is "dark".
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
const inCubic = Easing.bezier(0.55, 0, 1, 0.45);

function parse(text) {
  const out = [];
  const re = /\*\*(.+?)\*\*|\[\[(.+?)\]\]|__(.+?)__|(\S+)/g;
  let m;
  while ((m = re.exec(text))) {
    if (m[1]) m[1].split(/\s+/).forEach((w) => out.push({ w, kind: "bold" }));
    else if (m[2]) m[2].split(/\s+/).forEach((w) => out.push({ w, kind: "accent" }));
    else if (m[3]) m[3].split(/\s+/).forEach((w) => out.push({ w, kind: "light" }));
    else out.push({ w: m[4], kind: "plain" });
  }
  return out;
}

export default function KineticText({ item }) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const dur = durationInFrames / fps;
  const p = item.props || {};
  const words = parse(String(p.text ?? "Rent. **Tracked.**"));
  const size = Number(p.fontSize ?? 150);
  const accent = p.accentColor || "#7903F7";
  const stagger = Number(p.stagger ?? 0.09);
  const exitT = Number(p.exitDuration ?? 0.18);
  const ex = interpolate(t, [dur - exitT, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: inCubic });
  const dark = p.background === "dark";
  const brand = p.background === "brand"; // solid brand colour
  const tint = p.background === "tint"; // translucent brand colour over B-roll
  return (
    <AbsoluteFill style={{ backgroundColor: dark ? "#07040C" : brand ? accent : tint ? `${accent}99` : "transparent", alignItems: "center", justifyContent: "center" }}>
      {dark ? (
        <AbsoluteFill style={{ background: `radial-gradient(60% 55% at 50% 60%, ${accent}33 0%, transparent 70%)` }} />
      ) : null}
      <div
        style={{
          display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline",
          columnGap: size * 0.26, rowGap: size * 0.02, maxWidth: 1640, padding: "0 140px",
          fontFamily: '"Inter", sans-serif', fontSize: size, lineHeight: 1.02, letterSpacing: "-0.045em",
          transform: `translateY(${Number(p.offsetY ?? 0)}px) scale(${1 + ex * 0.06})`, opacity: 1 - ex, filter: `blur(${ex * 14}px)`,
        }}
      >
        {words.map((wd, i) => {
          const a = interpolate(t, [i * stagger, i * stagger + 0.38], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: outExpo });
          const weight = wd.kind === "light" ? 300 : wd.kind === "plain" ? 500 : 800;
          const color = wd.kind === "accent" && !brand && !tint ? accent : "#FFFFFF";
          return (
            <span key={i} style={{
              display: "inline-block", fontWeight: weight, color,
              opacity: a, transform: `translateY(${(1 - a) * size * 0.35}px)`, filter: `blur(${(1 - a) * 10}px)`,
              textShadow: dark || brand ? "none" : "0 6px 30px rgba(0,0,0,0.55)",
            }}>{wd.w}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
}
