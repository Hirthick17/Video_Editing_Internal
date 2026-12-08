// PromoCard: the workhorse scene of a vertical (or 16:9) promo, after the #1 reference (BramVisuals Short):
// flat brand background, a two-weight headline that builds word by word, an optional photo in a white-bordered
// rounded card, chips that pop in around it, and optional chat bubbles (the student's own phone, for POV).
// Props are plain strings so any agent can fill them: chips "A|B|C", bubbles "them:Text|me:Text".
// photoFit "contain" shows a whole screenshot/card instead of cropping it. Markup in headline: **bold** words are 800, the rest 400. Time is in seconds (fps-independent).
import React from "react";
import { AbsoluteFill, Img, useCurrentFrame, useVideoConfig, interpolate, spring, Easing } from "remotion";

const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

function words(text) {
  const out = [];
  const re = /\*\*(.+?)\*\*|(\S+)/g;
  let m;
  while ((m = re.exec(text))) {
    if (m[1]) m[1].split(/\s+/).forEach((w) => out.push({ w, b: true }));
    else out.push({ w: m[2], b: false });
  }
  return out;
}

export default function PromoCard({ item }) {
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const dur = durationInFrames / fps;
  const p = item.props || {};
  const wide = width > height;
  const brand = p.brandColor || "#7700F4";
  const bgMode = p.background || "brand";                     // brand | soft | white | none
  const bg = { brand, soft: "#F4EBFF", white: "#FFFFFF", none: "transparent" }[bgMode] ?? brand;
  const ink = bgMode === "brand" ? "#FFFFFF" : "#1A0638";
  const accent = bgMode === "brand" ? "#FFFFFF" : brand;
  const size = Number(p.headlineSize ?? (wide ? 92 : 96));
  const head = words(String(p.headline ?? "Your PG, **your voice.**"));
  const chips = String(p.chips ?? "").split("|").map((s) => s.trim()).filter(Boolean);
  const bubbles = String(p.bubbles ?? "").split("|").map((s) => s.trim()).filter(Boolean)
    .map((s) => ({ me: s.startsWith("me:"), text: s.replace(/^(me|them):/, "") }));
  const chipAt = Number(p.chipsAt ?? 0.9), bubbleAt = Number(p.bubblesAt ?? 0.6), gap = Number(p.stepGap ?? 0.45);
  const ex = interpolate(t, [dur - 0.25, dur], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });

  // layout: vertical = headline on top, card in the middle; wide = headline left, card right
  const cardW = wide ? 620 : 760, cardH = wide ? 760 : 900;
  const cardX = wide ? width - cardW - 170 : (width - cardW) / 2;
  const cardY = wide ? (height - cardH) / 2 : Number(p.cardTop ?? 560);
  const headX = wide ? 150 : 90, headY = wide ? height / 2 - size * 1.4 : Number(p.headlineTop ?? 230);
  const cardIn = spring({ frame: frame - Math.round(0.25 * fps), fps, config: { damping: 16, stiffness: 120 } });

  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden", fontFamily: '"Inter", sans-serif' }}>
      {bgMode === "brand" ? <AbsoluteFill style={{ background: "radial-gradient(70% 55% at 50% 45%, rgba(255,255,255,0.14) 0%, transparent 70%)" }} /> : null}
      <AbsoluteFill style={{ opacity: 1 - ex, transform: `translateY(${-ex * 60}px)` }}>
        <div style={{ position: "absolute", left: headX, top: headY, width: wide ? width * 0.42 : width - 2 * headX,
          display: "flex", flexWrap: "wrap", columnGap: size * 0.24, rowGap: size * 0.04, fontSize: size, lineHeight: 1.02,
          letterSpacing: "-0.045em", color: ink, justifyContent: wide ? "flex-start" : "center", textAlign: wide ? "left" : "center" }}>
          {head.map((x, i) => {
            const a = interpolate(t, [0.1 + i * 0.09, 0.5 + i * 0.09], [0, 1], { ...clamp, easing: outExpo });
            return <span key={i} style={{ fontWeight: x.b ? 800 : 400, color: x.b ? accent : ink, opacity: a, display: "inline-block",
              transform: `translateY(${(1 - a) * size * 0.4}px)`, filter: `blur(${(1 - a) * 8}px)` }}>{x.w}</span>;
          })}
        </div>
        {p.photoId ? (
          <div style={{ position: "absolute", left: cardX, top: cardY, width: cardW, height: cardH, borderRadius: 48, overflow: "hidden",
            border: "14px solid #FFFFFF", boxShadow: "0 40px 90px rgba(26,6,56,0.35)", transform: `scale(${0.86 + 0.14 * cardIn})`, opacity: cardIn }}>
            <Img src={p.photoId} style={{ width: "100%", height: "100%", objectFit: p.photoFit === "contain" ? "contain" : "cover", background: "#FFFFFF",
              transform: `scale(${1.08 - 0.08 * interpolate(t, [0, dur], [0, 1], clamp)})` }} />
          </div>
        ) : null}
        {chips.map((c, i) => {
          const s = spring({ frame: frame - Math.round((chipAt + i * gap) * fps), fps, config: { damping: 12, stiffness: 180 } });
          const left = i % 2 === 0;
          const x = p.photoId ? (left ? cardX - 70 : cardX + cardW - 330) : (width - 600) / 2;
          const y = p.photoId ? cardY + 90 + i * (cardH / Math.max(chips.length, 1)) : (wide ? height / 2 - 60 : 760) + i * 150;
          return (
            <div key={i} style={{ position: "absolute", left: x, top: y, transform: `scale(${Math.max(0, s)})`, transformOrigin: left ? "left center" : "right center",
              display: "flex", alignItems: "center", gap: 16, padding: "20px 30px", borderRadius: 999, background: "#FFFFFF",
              boxShadow: "0 18px 40px rgba(26,6,56,0.28)", color: "#1A0638", fontWeight: 700, fontSize: 40, letterSpacing: "-0.02em", whiteSpace: "nowrap" }}>
              <span style={{ width: 22, height: 22, borderRadius: 11, background: brand, flex: "none" }} />{c}
            </div>
          );
        })}
        {bubbles.length ? (
          <div style={{ position: "absolute", left: wide ? width * 0.55 : 90, right: wide ? 150 : 90, top: wide ? height * 0.3 : Number(p.bubblesTop ?? 760),
            display: "flex", flexDirection: "column", gap: 26 }}>
            {bubbles.map((b, i) => {
              const s = spring({ frame: frame - Math.round((bubbleAt + i * gap * 1.6) * fps), fps, config: { damping: 15, stiffness: 160 } });
              return (
                <div key={i} style={{ alignSelf: b.me ? "flex-end" : "flex-start", maxWidth: "78%", padding: "26px 34px", fontSize: 44, lineHeight: 1.2,
                  borderRadius: b.me ? "36px 36px 10px 36px" : "36px 36px 36px 10px", background: b.me ? "#FFFFFF" : "#2A0B57",
                  color: b.me ? "#1A0638" : "#FFFFFF", fontWeight: 500, opacity: s, transform: `translateY(${(1 - s) * 40}px) scale(${0.9 + 0.1 * s})`,
                  boxShadow: "0 14px 30px rgba(10,0,30,0.25)" }}>{b.text}</div>
              );
            })}
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
