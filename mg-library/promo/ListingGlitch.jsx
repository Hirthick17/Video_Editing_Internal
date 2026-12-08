// ListingGlitch: the student's phone shows a bright listing photo; at glitchAt it tears (RGB split + slices)
// into the real cramped room, which then fills the frame (POV: I walked in). Caption pill at the bottom.
// Props: brightId, realId (image asset ids), title (listing card text, no prices or ratings), caption, glitchAt (s).
import React from "react";
import { AbsoluteFill, Img, useCurrentFrame, useVideoConfig, interpolate, Easing, random } from "remotion";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const outExpo = Easing.bezier(0.16, 1, 0.3, 1);

export default function ListingGlitch({ item }) {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const p = item.props || {};
  const wide = width > height;
  const g = Number(p.glitchAt ?? 1.7);
  const tear = interpolate(t, [g, g + 0.35], [0, 1], clamp);                  // 0 = listing, 1 = real room
  const grow = interpolate(t, [g + 0.15, g + 0.8], [0, 1], { ...clamp, easing: outExpo }); // phone screen grows to full frame
  const shake = t > g && t < g + 0.4 ? (random(`s${frame}`) - 0.5) * 36 : 0;
  const pw = wide ? 470 : 780, ph = pw * 2.05;
  const px = (width - pw) / 2, py = (height - ph) / 2 + (wide ? 0 : -40);
  const L = px * (1 - grow), T = py * (1 - grow), W = pw + (width - pw) * grow, H = ph + (height - ph) * grow;
  const R = 64 * (1 - grow);
  const cap = interpolate(t, [g + 0.55, g + 0.9], [0, 1], { ...clamp, easing: outExpo });
  const slices = [0.12, 0.31, 0.55, 0.74];
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0614", overflow: "hidden", fontFamily: '"Inter", sans-serif' }}>
      <div style={{ position: "absolute", left: L + shake, top: T, width: W, height: H, borderRadius: R, overflow: "hidden",
        border: grow < 0.98 ? `${16 * (1 - grow)}px solid #0B0614` : "none", boxShadow: "0 0 0 3px rgba(255,255,255,0.12)" }}>
        {p.realId ? <Img src={p.realId} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: tear,
          transform: `scale(${1.12 - 0.08 * grow})` }} /> : null}
        <div style={{ position: "absolute", inset: 0, opacity: 1 - tear }}>
          {p.brightId ? <Img src={p.brightId} style={{ width: "100%", height: "62%", objectFit: "cover" }} /> : null}
          <div style={{ background: "#FFFFFF", height: "38%", padding: "36px 40px", display: "flex", flexDirection: "column", gap: 18 }}>
            <div style={{ fontSize: 46, fontWeight: 800, color: "#1A0638", letterSpacing: "-0.03em" }}>{String(p.title ?? "Spacious AC room")}</div>
            <div style={{ fontSize: 32, color: "#5B5470" }}>{String(p.subtitle ?? "Near college · Food included")}</div>
            <div style={{ display: "flex", gap: 14 }}>{["Wi-Fi", "AC", "Food"].map((c) => <span key={c} style={{ fontSize: 28, padding: "10px 20px",
              borderRadius: 99, background: "#F4EBFF", color: "#5A00B8", fontWeight: 600 }}>{c}</span>)}</div>
          </div>
        </div>
        {tear > 0 && tear < 1 ? slices.map((s, i) => (
          <div key={i} style={{ position: "absolute", left: (random(`x${i}${frame}`) - 0.5) * 120, top: `${s * 100}%`, width: "100%", height: `${6 + random(`h${i}`) * 8}%`,
            background: i % 2 ? "rgba(255,0,90,0.35)" : "rgba(0,220,255,0.35)", mixBlendMode: "screen" }} />
        )) : null}
      </div>
      {p.caption ? (
        <div style={{ position: "absolute", left: 0, right: 0, bottom: wide ? 90 : 300, display: "flex", justifyContent: "center", opacity: cap,
          transform: `translateY(${(1 - cap) * 30}px)` }}>
          <span style={{ padding: "22px 40px", borderRadius: 999, background: "rgba(11,6,20,0.78)", color: "#FFFFFF", fontSize: wide ? 56 : 58, fontWeight: 800,
            letterSpacing: "-0.03em" }}>{String(p.caption)}</span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
}
