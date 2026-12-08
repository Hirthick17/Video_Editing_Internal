// LoopMark: the four-bar mark (from the survey brief: four white bars slide in one after another, clockwise,
// and click into a square loop) on flat brand purple with a very slow soft-light sweep. Two modes:
//   mode "wipe": a purple wipe, the mark locks, then a two-weight headline (mid-video turn)
//   mode "end":  the premium close: mark locks (2 s), wordmark fades up, then CTA, URL, QR and a small line
// No particles, no lens flares. Props: wordmarkId (white PNG), qrId (QR PNG), cta, url, small, headline.
import React from "react";
import { AbsoluteFill, Img, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
const inOut = Easing.bezier(0.65, 0, 0.35, 1);

function Mark({ t, start, size, color = "#FFFFFF" }) {
  // Four bars of a square loop, each slightly overlapping the next corner (pinwheel), entering clockwise.
  const th = size * 0.2, L = size;
  const bars = [
    { x: 0, y: 0, w: L - th, h: th, from: [-1, 0] },          // top, slides in from the left
    { x: L - th, y: 0, w: th, h: L - th, from: [0, -1] },      // right, from above
    { x: th, y: L - th, w: L - th, h: th, from: [1, 0] },      // bottom, from the right
    { x: 0, y: th, w: th, h: L - th, from: [0, 1] },           // left, from below
  ];
  return (
    <div style={{ position: "relative", width: L, height: L }}>
      {bars.map((b, i) => {
        const a = interpolate(t, [start + i * 0.22, start + i * 0.22 + 0.32], [0, 1], { ...clamp, easing: outExpo });
        return <div key={i} style={{ position: "absolute", left: b.x, top: b.y, width: b.w, height: b.h, borderRadius: th * 0.18, background: color,
          opacity: a, transform: `translate(${(1 - a) * b.from[0] * L * 0.9}px, ${(1 - a) * b.from[1] * L * 0.9}px)` }} />;
      })}
    </div>
  );
}

export default function LoopMark({ item }) {
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const dur = durationInFrames / fps;
  const p = item.props || {};
  const wide = width > height;
  const brand = p.brandColor || "#7700F4";
  const mode = p.mode ?? "end";
  const sweep = interpolate(t, [0, dur], [-0.6, 1.6], clamp);
  const lockAt = mode === "end" ? 0.3 : 0.55;
  const snap = interpolate(t, [lockAt + 0.86, lockAt + 0.96, lockAt + 1.1], [1, 1.06, 1], clamp);   // the click
  const bg = (
    <>
      <AbsoluteFill style={{ backgroundColor: brand }} />
      <AbsoluteFill style={{ background: `linear-gradient(115deg, transparent ${(sweep - 0.35) * 100}%, rgba(255,255,255,0.10) ${sweep * 100}%, transparent ${(sweep + 0.35) * 100}%)` }} />
    </>
  );
  if (mode === "wipe") {
    const wipe = interpolate(t, [0, 0.45], [0, 1], { ...clamp, easing: inOut });
    const head = String(p.headline ?? "What if PG owners **actually listened?**");
    const ws = [];
    head.replace(/\*\*(.+?)\*\*|(\S+)/g, (_, b, n) => { (b || n).split(/\s+/).forEach((w) => ws.push({ w, b: Boolean(b) })); return ""; });
    const size = wide ? 96 : 104;
    const ex = interpolate(t, [dur - 0.25, dur], [0, 1], clamp);
    return (
      <AbsoluteFill style={{ overflow: "hidden", fontFamily: '"Inter", sans-serif', clipPath: `inset(${(1 - wipe) * 100}% 0 0 0)` }}>
        {bg}
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: wide ? 60 : 90, opacity: 1 - ex }}>
          <div style={{ transform: `scale(${snap})` }}><Mark t={t} start={lockAt} size={wide ? 170 : 220} /></div>
          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", columnGap: size * 0.24, maxWidth: wide ? 1500 : 900, fontSize: size,
            lineHeight: 1.04, letterSpacing: "-0.045em", color: "#FFFFFF", textAlign: "center" }}>
            {ws.map((x, i) => {
              const a = interpolate(t, [1.7 + i * 0.1, 2.1 + i * 0.1], [0, 1], { ...clamp, easing: outExpo });
              return <span key={i} style={{ fontWeight: x.b ? 800 : 400, opacity: a, transform: `translateY(${(1 - a) * 40}px)`, filter: `blur(${(1 - a) * 8}px)` }}>{x.w}</span>;
            })}
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }
  // end card
  const word = interpolate(t, [lockAt + 1.1, lockAt + 1.7], [0, 1], { ...clamp, easing: outExpo });
  const up = interpolate(t, [2.2, 2.9], [0, 1], { ...clamp, easing: inOut });          // mark + word move up to make room
  const cta = (k) => interpolate(t, [2.5 + k * 0.18, 3.0 + k * 0.18], [0, 1], { ...clamp, easing: outExpo });
  const ms = wide ? 150 : 200;
  return (
    <AbsoluteFill style={{ overflow: "hidden", fontFamily: '"Inter", sans-serif' }}>
      {bg}
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column",
        transform: `translateY(${-up * (wide ? 0 : 330)}px) ${wide ? `translateX(${-up * 420}px)` : ""}` }}>
        <div style={{ transform: `scale(${snap})` }}><Mark t={t} start={lockAt} size={ms} /></div>
        <div style={{ marginTop: 44, opacity: word, transform: `translateY(${(1 - word) * 24}px)` }}>
          {p.wordmarkId ? <Img src={p.wordmarkId} style={{ height: wide ? 96 : 120 }} /> : <span style={{ color: "#FFF", fontSize: 96, fontWeight: 800 }}>LupFut</span>}
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", ...(wide ? { right: 150, top: 0, bottom: 0, width: 760, justifyContent: "center" } : { left: 70, right: 70, top: 900 }),
        display: "flex", flexDirection: "column", alignItems: "center", gap: wide ? 30 : 40, textAlign: "center", color: "#FFFFFF" }}>
        {/* CTA + URL read as one unit: tight gap inside, the wider gap only before the QR */}
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: wide ? 4 : 6 }}>
          <div style={{ opacity: cta(0), transform: `translateY(${(1 - cta(0)) * 24}px)`, fontSize: wide ? 54 : 60, fontWeight: 600, letterSpacing: "-0.02em", lineHeight: 1.1 }}>
            {String(p.cta ?? "Take the survey")}</div>
          <div style={{ opacity: cta(1), transform: `translateY(${(1 - cta(1)) * 24}px)`, fontSize: wide ? 78 : 88, fontWeight: 800, letterSpacing: "-0.035em", lineHeight: 1.05 }}>
            {String(p.url ?? "lupfut.in/pgvoice")}</div>
        </div>
        {p.qrId ? (
          <div style={{ opacity: cta(2), transform: `scale(${0.9 + 0.1 * cta(2)})`, padding: 26, borderRadius: 40, background: "#FFFFFF",
            boxShadow: "0 0 0 8px rgba(255,255,255,0.25)" }}>
            <Img src={p.qrId} style={{ width: wide ? 300 : 360, height: wide ? 300 : 360, display: "block" }} />
          </div>
        ) : null}
        <div style={{ opacity: cta(3) * 0.92, fontSize: wide ? 30 : 34, fontWeight: 500, letterSpacing: "-0.01em" }}>
          {String(p.small ?? "Private · No name, no phone number · Get your PG profile")}</div>
      </div>
    </AbsoluteFill>
  );
}
