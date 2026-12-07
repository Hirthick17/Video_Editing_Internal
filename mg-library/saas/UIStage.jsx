// UIStage: a real product screenshot staged like a SaaS launch video (Zelios-style).
// Dark brand-tinted background, tilted 3D card that settles + slow camera push, cursor glide → click ripple →
// result pill, optional second image (e.g. an invoice PDF) sliding in, kinetic headline on top.
// Screenshot crop is given in the image's native pixels (cropX/Y/W/H of imgW×imgH).
import React from "react";
import { AbsoluteFill, Img, useCurrentFrame, useVideoConfig, interpolate, spring, Easing } from "remotion";

const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
const inOut = Easing.bezier(0.65, 0, 0.35, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };

function Headline({ text, t, accent, size }) {
  const words = [];
  const re = /\*\*(.+?)\*\*|\[\[(.+?)\]\]|(\S+)/g;
  let m;
  while ((m = re.exec(text))) {
    if (m[1]) m[1].split(/\s+/).forEach((w) => words.push({ w, k: "b" }));
    else if (m[2]) m[2].split(/\s+/).forEach((w) => words.push({ w, k: "a" }));
    else words.push({ w: m[3], k: "p" });
  }
  return (
    <div style={{ position: "absolute", top: 56, left: 0, right: 0, display: "flex", justifyContent: "center", gap: size * 0.26,
      fontFamily: '"Inter", sans-serif', fontSize: size, letterSpacing: "-0.045em", lineHeight: 1 }}>
      {words.map((x, i) => {
        const a = interpolate(t, [0.15 + i * 0.08, 0.55 + i * 0.08], [0, 1], { ...clamp, easing: outExpo });
        return (
          <span key={i} style={{ fontWeight: x.k === "p" ? 400 : 800, color: x.k === "a" ? accent : "#FFFFFF",
            opacity: a, transform: `translateY(${(1 - a) * 36}px)`, filter: `blur(${(1 - a) * 8}px)` }}>{x.w}</span>
        );
      })}
    </div>
  );
}

function Cursor({ x, y, press }) {
  return (
    <svg width="44" height="56" viewBox="0 0 22 28" style={{ position: "absolute", left: x - 4, top: y - 2,
      transform: `scale(${1 - press * 0.18})`, transformOrigin: "4px 2px", filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.45))" }}>
      <path d="M2 1 L2 22 L7.5 17 L11 26 L14.5 24.5 L11 15.8 L18.5 15.8 Z" fill="#FFFFFF" stroke="#0B0414" strokeWidth="1.6" strokeLinejoin="round" />
    </svg>
  );
}

export default function UIStage({ item }) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const dur = durationInFrames / fps;
  const p = item.props || {};
  const accent = p.accentColor || "#7903F7";
  const brandBg = (p.theme ?? "brand") === "brand"; // brand = brand-colour background, white text
  const imgW = Number(p.imgW ?? 3840), imgH = Number(p.imgH ?? 2160);
  const cx = Number(p.cropX ?? 0), cy = Number(p.cropY ?? 0), cw = Number(p.cropW ?? imgW), ch = Number(p.cropH ?? imgH);
  // card fits the crop into 1400×720 under the headline
  const s = Math.min(1400 / cw, 720 / ch);
  const W = cw * s, H = ch * s;
  const enter = interpolate(t, [0, 0.9], [0, 1], { ...clamp, easing: outExpo });
  const push = interpolate(t, [0, dur], [0, 1], clamp);
  const ex = interpolate(t, [dur - 0.22, dur], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const rotX = 22 - 16 * enter, rotY = -16 + 11 * enter;
  const scale = (0.86 + 0.14 * enter) * (1 + 0.05 * push);
  // cursor path in card pixels
  const c0x = Number(p.cursorX0 ?? 0.15) * W, c0y = Number(p.cursorY0 ?? 0.85) * H;
  const c1x = Number(p.cursorX1 ?? 0.6) * W, c1y = Number(p.cursorY1 ?? 0.4) * H;
  const clickAt = Number(p.clickAt ?? 1.8);
  const mv = interpolate(t, [clickAt - 1.0, clickAt - 0.08], [0, 1], { ...clamp, easing: inOut });
  const curX = c0x + (c1x - c0x) * mv, curY = c0y + (c1y - c0y) * mv;
  const press = interpolate(t, [clickAt - 0.06, clickAt, clickAt + 0.12], [0, 1, 0], clamp);
  const ripple = interpolate(t, [clickAt, clickAt + 0.55], [0, 1], clamp);
  const pillS = spring({ frame: frame - Math.round((clickAt + 0.12) * fps), fps, config: { damping: 12, stiffness: 180 } });
  const showCursor = t > 0.5 ? interpolate(t, [0.5, 0.8], [0, 1], clamp) : 0;
  const secondAt = Number(p.secondAt ?? 99);
  const sec = interpolate(t, [secondAt, secondAt + 0.7], [0, 1], { ...clamp, easing: outExpo });
  const sW = Number(p.secondW ?? 1240), sH = Number(p.secondH ?? 1754);
  const sScale = 760 / sH;
  return (
    <AbsoluteFill style={{ backgroundColor: brandBg ? accent : "#07040C", overflow: "hidden" }}>
      <AbsoluteFill style={{ background: brandBg ? "radial-gradient(60% 65% at 50% 60%, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0.05) 50%, transparent 78%)" : `radial-gradient(55% 60% at 50% 62%, ${accent}55 0%, ${accent}12 45%, transparent 75%)` }} />
      <AbsoluteFill style={{ opacity: 1 - ex, transform: `translateY(${-ex * 80}px)`, filter: `blur(${ex * 12}px)` }}>
        <Headline text={String(p.headline ?? "Rent, **at a glance.**")} t={t} accent={brandBg ? "#FFFFFF" : accent} size={Number(p.headlineSize ?? 96)} />
        <div style={{ position: "absolute", left: 960 - W / 2, top: 620 - H / 2 + 50, width: W, height: H, perspective: 2200 }}>
          <div style={{ width: W, height: H, transform: `rotateX(${rotX}deg) rotateY(${rotY}deg) scale(${scale})`,
            transformOrigin: "50% 50%", opacity: enter, borderRadius: 22, overflow: "hidden", position: "relative",
            boxShadow: `0 40px 120px rgba(0,0,0,0.6), 0 0 0 1.5px rgba(255,255,255,0.18), 0 0 90px ${accent}55`, backgroundColor: "#FFFFFF" }}>
            {p.screenId ? (
              <Img src={p.screenId} style={{ position: "absolute", width: imgW * s, height: imgH * s, left: -cx * s, top: -cy * s }} />
            ) : null}
            <div style={{ position: "absolute", left: curX - 60 * ripple, top: curY - 60 * ripple, width: 120 * ripple, height: 120 * ripple,
              borderRadius: "50%", border: `4px solid ${accent}`, opacity: (1 - ripple) * (ripple > 0 ? 1 : 0) }} />
            {p.pillText ? (
              <div style={{ position: "absolute", left: Number(p.pillX ?? 0.5) * W, top: Number(p.pillY ?? 0.2) * H,
                transform: `translate(-50%, -50%) scale(${Math.max(0, pillS)})`, display: "flex", alignItems: "center", gap: 14,
                padding: "16px 30px", borderRadius: 999, backgroundColor: accent, color: "#FFFFFF", whiteSpace: "nowrap",
                fontFamily: '"Inter", sans-serif', fontWeight: 700, fontSize: 34, letterSpacing: "-0.02em",
                boxShadow: `0 16px 40px ${accent}88` }}>
                <svg width="30" height="30" viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#FFFFFF" />
                  <path d="M6.5 12.5 L10.3 16.2 L17.5 8.5" fill="none" stroke={accent} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" /></svg>
                {String(p.pillText)}
              </div>
            ) : null}
            {showCursor ? <div style={{ opacity: showCursor }}><Cursor x={curX} y={curY} press={press} /></div> : null}
          </div>
        </div>
        {p.secondId && sec > 0 ? (
          <div style={{ position: "absolute", left: 1920 - 140 - sW * sScale, top: 230, width: sW * sScale, height: sH * sScale,
            transform: `translateX(${(1 - sec) * 500}px) rotate(${(1 - sec) * 8 + 3}deg)`, opacity: sec, borderRadius: 14, overflow: "hidden",
            boxShadow: `0 30px 90px rgba(0,0,0,0.6), 0 0 70px ${accent}66` }}>
            <Img src={p.secondId} style={{ width: sW * sScale, height: sH * sScale }} />
          </div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
}
