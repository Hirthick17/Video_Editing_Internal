// Outro (light): payment-app style lockup. Full wordmark from frame 0 (never wiped or clipped), tagline tucked tight under
// it, CTA pill below. One centred column whose rows unfold from height 0, so the block is centred at every frame.
// Leave `url` empty until the domain exists; fill it and the line appears under the pill.
// logoPad = empty share of the PNG under the ink, cancelled so `gap` is the real distance from logo ink to tagline line box.
import React from "react";
import { AbsoluteFill, Img, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
const inOut = Easing.bezier(0.65, 0, 0.35, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

export default function Outro({ item }) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p = item.props || {};
  const accent = p.accentColor || "#9333FF";
  const bg = p.backgroundColor || "#FFFFFF";
  const logoW = Number(p.logoWidth ?? 1100);
  const logoH = logoW / Number(p.logoRatio ?? 1796 / 492);
  const logoPad = Number(p.logoPad ?? 0.05);
  const gap = Number(p.gap ?? 0);
  const size = Number(p.taglineSize ?? 92);
  const tagAt = Number(p.taglineAt ?? 1.2), ctaAt = Number(p.ctaAt ?? 2.7);
  const settle = interpolate(t, [0, 0.5], [0, 1], { ...clamp, easing: outExpo });
  const tagOpen = interpolate(t, [tagAt - 0.4, tagAt], [0, 1], { ...clamp, easing: inOut });
  const tag = interpolate(t, [tagAt - 0.12, tagAt + 0.3], [0, 1], { ...clamp, easing: outExpo });
  const ctaOpen = interpolate(t, [ctaAt - 0.4, ctaAt], [0, 1], { ...clamp, easing: inOut });
  const pill = interpolate(t, [ctaAt - 0.08, ctaAt + 0.35], [0, 1], { ...clamp, easing: outExpo });
  const pulse = 1 + 0.025 * Math.max(0, Math.sin((t - ctaAt - 0.5) * Math.PI * 1.6)) * (t > ctaAt + 0.5 ? 1 : 0);
  const tagH = size * 1.12 + gap - logoH * logoPad;
  const ctaH = 56 + 112 + (p.url ? 66 : 0);
  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ background: `radial-gradient(45% 45% at 50% 50%, ${accent}14 0%, transparent 72%)` }} />
      <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: '"Inter", sans-serif' }}>
        <div style={{ width: logoW, height: logoH, transform: `scale(${0.94 + 0.06 * settle})` }}>
          {p.logoId ? <Img src={p.logoId} style={{ width: logoW, height: logoH }} /> : null}
        </div>
        <div style={{ height: tagOpen * tagH, width: 1920, position: "relative" }}>
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, textAlign: "center", fontSize: size, lineHeight: 1.12, fontWeight: 700,
            letterSpacing: "-0.04em", color: accent, whiteSpace: "nowrap", opacity: tag, transform: `translateY(${(1 - tag) * 18}px)` }}>
            {String(p.tagline ?? "Loop with the future.")}
          </div>
        </div>
        <div style={{ height: ctaOpen * ctaH, width: 1920, position: "relative" }}>
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, display: "flex", flexDirection: "column", alignItems: "center", opacity: pill, transform: `translateY(${(1 - pill) * 18}px)` }}>
            <div style={{ height: 112, display: "flex", alignItems: "center", padding: "0 64px", borderRadius: 999, transform: `scale(${pulse})`,
              backgroundColor: accent, color: "#FFFFFF", fontWeight: 700, fontSize: 54, lineHeight: 1, letterSpacing: "-0.03em" }}>
              {String(p.cta ?? "Start your pilot program")}
            </div>
            {p.url ? <div style={{ height: 66, lineHeight: "78px", color: accent, fontWeight: 600, fontSize: 40 }}>{String(p.url)}</div> : null}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
