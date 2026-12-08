// PhoneFrame: a phone around a screen recording that sits on the track BELOW it, so the recording stays a normal,
// trimmable video clip on the ChatCut timeline. Use two copies on two tracks:
//   layer "back"  (under the video): background + headline + chips row
//   layer "front" (over the video):  the phone bezel and island only (transparent screen)
// Place the video at the rect this component reports in its props (screenX/Y/W/H, canvas pixels) with borderRadius = screenRadius.
// Defaults fit a 1170x2532 recording: 9:16 → 656x1420 at (212,400); 16:9 → 434x940 at (1236,70).
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

function screenRect(width, height) {
  return width > height ? { x: 1236, y: 70, w: 434, h: 940 } : { x: 212, y: 400, w: 656, h: 1420 };
}

export default function PhoneFrame({ item }) {
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const dur = durationInFrames / fps;
  const p = item.props || {};
  const wide = width > height;
  const r = screenRect(width, height);
  const x = Number(p.screenX ?? r.x), y = Number(p.screenY ?? r.y), w = Number(p.screenW ?? r.w), h = Number(p.screenH ?? r.h);
  const rad = Number(p.screenRadius ?? 58), bez = Number(p.bezel ?? 18);
  const brand = p.brandColor || "#7700F4";
  const ex = interpolate(t, [dur - 0.2, dur], [0, 1], clamp);
  if ((p.layer ?? "back") === "front") {
    return (
      <AbsoluteFill style={{ opacity: 1 - ex }}>
        <div style={{ position: "absolute", left: x - bez, top: y - bez, width: w + 2 * bez, height: h + 2 * bez, borderRadius: rad + bez,
          border: `${bez}px solid #0B0614`, boxShadow: "0 0 0 3px rgba(255,255,255,0.18), 0 50px 120px rgba(10,0,30,0.55)" }} />
        <div style={{ position: "absolute", left: x + w / 2 - w * 0.17, top: y + 16, width: w * 0.34, height: 34, borderRadius: 20, background: "#0B0614" }} />
      </AbsoluteFill>
    );
  }
  const parts = String(p.headline ?? "Just tap · Private · Your PG profile").split("·").map((s) => s.trim()).filter(Boolean);
  const size = Number(p.headlineSize ?? (wide ? 84 : 54));
  return (
    <AbsoluteFill style={{ backgroundColor: brand, overflow: "hidden", fontFamily: '"Inter", sans-serif' }}>
      <AbsoluteFill style={{ background: "radial-gradient(60% 50% at 50% 60%, rgba(255,255,255,0.16) 0%, transparent 72%)" }} />
      <div style={{ position: "absolute", opacity: 1 - ex, ...(wide ? { left: 150, top: height / 2 - size * 1.9, width: width * 0.45, flexDirection: "column", alignItems: "flex-start" }
        : { left: 40, right: 40, top: Math.max(60, y - 200), justifyContent: "center", flexWrap: "nowrap" }), display: "flex", gap: wide ? 18 : 16 }}>
        {parts.map((s, i) => {
          const a = interpolate(t, [0.15 + i * 0.22, 0.6 + i * 0.22], [0, 1], { ...clamp, easing: outExpo });
          return (
            <span key={i} style={{ opacity: a, transform: `translateY(${(1 - a) * 30}px)`, color: "#FFFFFF", fontSize: size, fontWeight: i === 0 ? 800 : 500,
              letterSpacing: "-0.04em", lineHeight: 1.05, padding: wide ? 0 : "10px 26px", borderRadius: 999, background: wide || i === 0 ? "transparent" : "rgba(255,255,255,0.16)" }}>{s}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
}
