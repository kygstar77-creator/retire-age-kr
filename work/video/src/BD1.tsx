// BD-1(분당 선도지구 145곳 네 해 실거래) 롱폼 화면 — 12/8 PD: SN1.tsx 그대로(새 부품 DongMap·flow3는 motion이 Mo에 붙임). props work/video/bd1.json ← ep/BD-1/bd1props.py
// NDX-1(나스닥100 고점 회복 날수) 롱폼 화면 — 12/1 PD: CC1.tsx 그대로 + Mo에 DealDots(deals). props work/video/ndx1.json ← ep/NDX-1/ndx1props.py
// CC-1(커버드콜 vs 일반 배당 ETF) 롱폼 화면 — 11/25 PD: KOSPI1.tsx 그대로(이름만). props work/video/cc1.json ← ep/CC-1/cc1props.py
// KOSPI-1(코스피 하루 -5% 24번) 롱폼 화면 — 11/20 PD: H5.tsx 그대로(이름만). props work/video/kospi1.json ← ep/KOSPI-1/kospi1props.py
// H-5(송도 실거래) 롱폼 화면 — 11/17 PD: JT1.tsx 그대로(이름만). props work/video/h5.json ← ep/H-5/h5props.py
// JT-1(주택연금) 롱폼 화면 — 11/16 PD: N3.tsx 틀 그대로 + 움직이는 판 SumRace(race·gap, motion 11/16). props work/video/jt1.json ← ep/JT-1/jt1props_pd.py
// N-3 "연봉 실수령액 사다리" 화면 — 재료 work/video/n3.json(ep/N-3/n3props.py). 11/14 PD: H4.tsx 그대로 복사(이름만 바꿈) + Mo에 N-3 움직이는 판 넷(cap CapStop·mean MeanPull·blocks PayBlocks·stairs RaiseStairs, 재료 ep/N-3/motion_preview/n3_motion.json).
// (J1 머리말) J-1 화면 — 재료 work/video/j1.json(ep/J-1/j1props.py). 10/22 PD: H3.tsx(10/21 판 바깥 어둡게까지) 복사 + 표(KTable, parts/t1kit).
// H3와 다른 곳: KIND에 table(KTable) 더함. 가상 인물 없음(badge 빈 값).
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, Freeze, interpolate, staticFile, useCurrentFrame, Easing, delayRender, continueRender} from 'remotion';
import {sfxPlan, SfxTrack, Chime, CH_PRE, isChapter, DuckedMusic} from './parts/human';
import {T, F, CL, FONT_CSS, Flame, HandCircle} from './parts/fm';
import {TallyFrame, TallyCaption, TallyLine, TallyArt, SAFE} from './motion/TallyFrame';
import {TallyBroll} from './motion/TallyBroll';
import {TallyBars} from './motion/TallyBars';
import {tallyStarts} from './motion/TallyFrame';
import {EqStack} from './motion/EqStack';
import {LoanSteps} from './motion/LoanSteps';
import {DaysOver} from './motion/DaysOver';
import {CrossOver} from './motion/CrossOver';
import {SameDirDots} from './motion/SameDirDots';
import {KTable} from './parts/t1kit';
import {CapStop} from './motion/CapStop';
import {MeanPull} from './motion/MeanPull';
import {PayBlocks} from './motion/PayBlocks';
import {RaiseStairs} from './motion/RaiseStairs';
import {SumRace} from './motion/SumRace';
import {EndFlip} from './motion/EndFlip';
import {DealDots} from './motion/DealDots';
import {TileMap} from './motion/TileMap';
import {StageLadder} from './motion/StageLadder';
import {RiseOver} from './motion/RiseOver';
import {MonthGrid} from './motion/MonthGrid';
import {DongMap} from './motion/DongMap';
import {Flow3} from './motion/Flow3';
import {ChapterStrip, StripChapter} from './motion/ChapterStrip';
import {ChapterAsk, ChapterAskProps} from './motion/ChapterAsk';
import {Sonpum} from './bd1s/Sonpum';
import {GfxScene, gfxSpans, askChapters} from './parts/gfx';
import {Tour} from './bd1s/Tour';
import {CREDIT_H} from './parts/map';

type CLine = {text: string; audio: string | null; frames: number; cap?: string | null};
type CScene = {kind: string; lines: CLine[]; frames: number; data: any};
export type BD1Props = {fps: number; scenes: CScene[]; boxOn?: number | null; boxOff?: number | null; boxFlip?: number; boxQ?: string; boxA?: string; boxLabel?: string; badge: string; strip?: {chapters: StripChapter[]; starts: number[]; total: number; topic?: string | null; side?: 'right' | 'left'; dark: [number, number][]; hide?: [number, number][]; top?: number; fs?: number}};
export const bd1Frames = (p: BD1Props) => p.scenes.reduce((a, s) => a + s.frames, 0);

const COL: Record<string, string> = {accent: T.accent, fall: T.fall, rise: T.rise, ink: T.ink};
const col = (c?: string) => COL[c || 'ink'] || T.ink;
const out = Easing.out(Easing.cubic);
const ease = (f: number, a: number, d = 14) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: out});
const starts = (ls: CLine[]) => { const o: number[] = []; let a = 0; for (const l of ls) { o.push(a); a += l.frames; } return o; };
const lineAt = (ls: CLine[], f: number) => { const st = starts(ls); let k = 0; st.forEach((a, i) => { if (f >= a) k = i; }); return k; };
// 줄 안 박자: 7초 넘는 줄은 가운데에서 한 번 더 바뀐다 → 장면 안 박자 번호(0,1,2…)
const beatAt = (ls: CLine[], f: number) => { const st = starts(ls); let b = 0; ls.forEach((l, i) => { if (f >= st[i] && i > 0) b++; if (l.frames > 210 && f >= st[i] + l.frames / 2) b++; }); return b; };
const tl = (ls: CLine[]): TallyLine[] => ls.map(l => ({text: l.text.replace(/^"|"$/g, ''), frames: l.frames, cap: l.cap ?? null}));
const bigSize = (t: string, room: number, max: number) => { const u = [...t].reduce((a, c) => a + (/[ㄱ-힝]/.test(c) ? 1 : /\s/.test(c) ? 0.3 : 0.6), 0); return Math.max(84, Math.min(max, Math.floor(room / Math.max(1, u)))); };
const art = (icon?: string, color?: string): TallyArt | null => icon ? {kind: 'icon', icon, license: 'lucide ISC', color} : null;

// 강조 칸: 박자가 홀수면 큰 값 뒤에 연주황 띠가 깔린다(화면 그래픽 영역 4% 넘게 바뀜)
const Pulse: React.FC<{s: CScene; x: number; y: number; w: number; h: number}> = ({s, x, y, w, h}) => {
  const f = useCurrentFrame(); const b = beatAt(s.lines, f);
  return b % 2 === 1 ? <div style={{position: 'absolute', left: x, top: y, width: w, height: h, background: T.soft, borderRadius: 28}} /> : null;
};

// ───────── 판 ─────────
// 종이 결: 판 위에 paper.png를 곱하기로 — 흰 판이 노트처럼(디렉터 노트 '구겨진 흰 종이')
const Paper: React.FC = () => null;   // 10/19: 종이 결은 TallyFrame(PaperBg)이 화면 전체에 깐다
const textW = (t: string, z: number) => [...t].reduce((a, c) => a + (/[ㄱ-힝]/.test(c) ? 0.92 : /\s/.test(c) ? 0.25 : /[,.]/.test(c) ? 0.28 : /%/.test(c) ? 0.85 : 0.6), 0) * z;
// 답 열기: rv 전에는 '?', rv에 열리고 rv+10부터 손 동그라미
const Reveal: React.FC<{f: number; rv?: number | null; v: string; z: number; c: string; cy: number}> = ({f, rv, v, z, c, cy}) => {
  const q = rv != null && f < rv; const ao = rv != null ? ease(f, rv, 12) : 1;
  const circ = rv != null ? interpolate(f, [rv + 10, rv + 34], [0, 1], {...CL, easing: Easing.inOut(Easing.quad)}) : 0; const w = textW(v, z);
  return <div style={{position: 'relative'}}>
    {q ? <div style={{...F, fontWeight: 800, fontSize: z, lineHeight: 1.18, color: T.ink3, whiteSpace: 'nowrap'}}>?</div>
      : <div style={{...F, fontWeight: 800, fontSize: z, lineHeight: 1.18, color: c, letterSpacing: -4, whiteSpace: 'nowrap', opacity: ao, transform: `scale(${0.9 + 0.1 * ao})`}}>{v}</div>}
    {!q && rv != null ? <svg width={w + z} height={z * 1.6} style={{position: 'absolute', left: '50%', top: cy - z * 0.8, marginLeft: -(w + z) / 2, overflow: 'visible'}}><HandCircle cx={(w + z) / 2} cy={z * 0.8} rx={w / 2 + z * 0.35} ry={z * 0.7} p={circ} /></svg> : null}
  </div>;
};

const Big: React.FC<{s: CScene}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.data; const o = ease(f, 4, 16); const z = bigSize(d.v, 1600, 210);
  return (
    <TallyFrame title={d.title} art={art(d.icon, d.c ? col(d.c) : undefined)} source={d.source} chapter={d.chapter} lines={tl(s.lines)}>
      <Paper />
      <div style={{position: 'absolute', left: 100, width: 1720, top: 330 + (210 - z) * 0.5, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o, transform: `scale(${0.94 + 0.06 * o})`}}>
        <Reveal f={f} rv={d.rv} v={d.v} z={z} c={col(d.c)} cy={z * 0.59} />
        {d.s ? <div style={{...F, fontWeight: 700, fontSize: 46, color: T.ink2, marginTop: 22, whiteSpace: 'nowrap'}}>{d.s}</div> : null}
      </div>
    </TallyFrame>
  );
};

// 식 한 장(견본 Eq): 윗줄 '달러로 a × 1달러 값 b1→b2', 아랫줄 '= 원화로 ?' → rv에 답이 열리고 동그라미
const Cell: React.FC<{label: string; v: string; o: number; size: number; w: number}> = ({label, v, o, size, w}) => (
  <div style={{width: w, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o, transform: `translateY(${(1 - o) * 24}px)`}}>
    <div style={{...F, fontWeight: 700, fontSize: 40, color: T.ink2, marginBottom: 14, whiteSpace: 'nowrap'}}>{label}</div>
    <div style={{...F, fontWeight: 800, fontSize: size, color: T.ink, letterSpacing: -4, lineHeight: 1.05, whiteSpace: 'nowrap'}}>{v}</div>
  </div>
);
const Eq: React.FC<{s: CScene}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.data; const o1 = ease(f, 14); const o2 = ease(f, 28);
  return (
    <TallyFrame title={d.title} art={null} source={d.source} chapter={d.chapter} lines={tl(s.lines)}>
      <Paper />
      {d.ctx ? <div style={{position: 'absolute', left: 0, width: 1920, top: 236, textAlign: 'right', paddingRight: 140, boxSizing: 'border-box', ...F, fontWeight: 700, fontSize: 26, color: T.ink3, opacity: ease(f, 6)}}>{d.ctx}</div> : null}
      <div style={{position: 'absolute', left: 0, width: 1920, top: 330, display: 'flex', justifyContent: 'center', alignItems: 'flex-end', gap: 48}}>
        <Cell label="달러로" v={d.a} o={ease(f, 0)} size={110} w={430} />
        <div style={{...F, fontWeight: 700, fontSize: 96, color: T.ink3, opacity: o1, lineHeight: 1.1}}>×</div>
        <Cell label="1달러 값" v={`${d.b1} → ${d.b2}`} o={o1} size={84} w={900} />
      </div>
      <div style={{position: 'absolute', left: 0, width: 1920, top: 570, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 110, opacity: o2}}>
        <div style={{...F, fontWeight: 700, fontSize: 96, color: T.ink3}}>=</div>
        <div style={{...F, fontWeight: 700, fontSize: 48, color: T.ink2}}>원화로</div>
        <div style={{minWidth: 300, display: 'flex', justifyContent: 'center'}}><Reveal f={f} rv={d.rv} v={d.ans} z={180} c={T.accent} cy={106} /></div>
      </div>
    </TallyFrame>
  );
};

// 얼굴 없는 실사(견본 Live): 옛날 이야기는 바랜 색, who = 왼쪽 위 이름표, say = 큰 한 줄(숫자 금지)
const PAST = 'sepia(0.28) saturate(0.82) contrast(1.06) brightness(0.92)';
const Live: React.FC<{s: CScene}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.data; const z = interpolate(f, [0, s.frames], d.zoom || [1.04, 1.12], CL); const o = ease(f, 0, 8); const so = ease(f, 10, 16);
  if (!d.license) throw new Error('live: license 칸 비었음');
  if (d.say && /\d/.test(d.say)) throw new Error('live: say에 숫자 금지');
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <style>{FONT_CSS}</style>
      <AbsoluteFill style={{transform: `scale(${z})`, filter: `${d.past ? PAST : 'saturate(0.95)'} brightness(${0.55 + 0.45 * o})`}}>
        <OffthreadVideo src={staticFile(d.src)} trimBefore={d.from || 0} muted style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${d.x ?? 50}% 50%`}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(10,11,14,0.6) 0%, rgba(10,11,14,0) 30%)'}} />
      <div style={{position: 'absolute', left: SAFE.left, top: 18, display: 'flex', alignItems: 'center', gap: 10}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 8, background: 'rgba(16,17,20,0.55)', borderRadius: 8, padding: '2px 10px'}}><Flame size={18} /><span style={{...F, fontWeight: 700, fontSize: 21, color: '#fff'}}>파이어맵</span></div></div>
      {d.who ? <div style={{position: 'absolute', left: SAFE.left, top: 70, opacity: so, ...F, fontWeight: 700, fontSize: 26, color: '#fff', background: 'rgba(16,17,20,0.62)', borderRadius: 8, padding: '4px 14px'}}>{d.who}</div> : null}
      {d.say ? <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(10,11,14,0.6) 0%, rgba(10,11,14,0) 55%)'}} /> : null}
      {d.say ? <div style={{position: 'absolute', left: SAFE.left + 20, top: 340, width: 1300, opacity: so, transform: `translateY(${(1 - so) * 18}px)`, ...F, fontWeight: 700, fontSize: bigSize(d.say, 2400, 92), lineHeight: 1.2, color: '#fff', letterSpacing: -2, wordBreak: 'keep-all', textShadow: '0 2px 30px rgba(0,0,0,0.6)'}}>{d.say}</div> : null}
      <div style={{position: 'absolute', right: 40, bottom: 18, ...F, fontWeight: 500, fontSize: 15, color: 'rgba(255,255,255,0.65)'}}>{d.license}</div>
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};

// 고정 여는 말·맺는 말 판: 어두운 바탕 + 파이어맵 + 한 줄(날짜·다음 편은 화면 글자로만)
const Brand: React.FC<{s: CScene}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.data; const o = ease(f, 2, 16); const o2 = ease(f, 18, 16);
  return (
    <AbsoluteFill style={{background: T.dbg}}>
      <style>{FONT_CSS}</style>
      <div style={{position: 'absolute', left: 0, width: 1920, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o, transform: `scale(${0.96 + 0.04 * o})`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 24}}><Flame size={96} /><span style={{...F, fontWeight: 800, fontSize: 120, color: '#fff', letterSpacing: -3}}>파이어맵</span></div>
        <div style={{...F, fontWeight: 700, fontSize: 56, color: T.daccent, marginTop: 48, opacity: o2, whiteSpace: 'nowrap'}}>{d.line}</div>
        {d.sub ? <div style={{...F, fontWeight: 500, fontSize: 34, color: 'rgba(255,255,255,0.7)', marginTop: 22, opacity: o2, whiteSpace: 'nowrap'}}>{d.sub}</div> : null}
      </div>
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};

const Pair: React.FC<{s: CScene}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.data; const st = starts(s.lines);
  const at2 = d.at2 != null ? st[Math.min(d.at2, st.length - 1)] : (s.lines.length > 1 ? st[1] : Math.round(s.lines[0].frames * 0.45));
  const one = (v: string, sub: string, c: string, a: number, x: number, rv?: number) => { const o = rv != null ? ease(f, 4, 14) : ease(f, a, 14); const z = bigSize(v, 760, 170);
    return <div style={{position: 'absolute', left: x, width: 800, top: 350, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o, transform: `translateY(${(1 - o) * 20}px)`}}>
      {rv != null ? <Reveal f={f} rv={rv} v={v} z={z} c={col(c)} cy={z * 0.57} /> : <div style={{...F, fontWeight: 800, fontSize: z, lineHeight: 1.15, color: col(c), letterSpacing: -4, whiteSpace: 'nowrap'}}>{v}</div>}
      <div style={{...F, fontWeight: 700, fontSize: 44, color: T.ink2, marginTop: 18, whiteSpace: 'nowrap'}}>{sub}</div></div>; };
  return (
    <TallyFrame title={d.title} art={art(d.icon)} source={d.source} chapter={d.chapter} lines={tl(s.lines)}>
      <Paper />
      {one(d.v1, d.s1, d.c1, 4, 160)}
      <div style={{position: 'absolute', left: 940, top: 360, width: 40, height: 220, borderLeft: `3px solid ${T.line}`}} />
      {one(d.v2, d.s2, d.c2, at2, 960, d.rv ?? at2)}
    </TallyFrame>
  );
};

const Rows: React.FC<{s: CScene}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.data; const st = starts(s.lines); const rows: [string, string?, string?, number?][] = d.rows;
  const n = rows.length; const fs = n >= 4 ? 52 : 60; const rh = n >= 4 ? 112 : 136;
  const show = (i: number) => { const at = rows[i][3]; if (at == null) return 4 + i * 8; return at >= st.length ? st[st.length - 1] + s.lines[st.length - 1].frames / 2 : st[at]; };
  const k = (() => { let j = 0; rows.forEach((_, i) => { if (f >= show(i)) j = i; }); return j; })();
  return (
    <TallyFrame title={d.title} art={art(d.icon)} source={d.source} chapter={d.chapter} lines={tl(s.lines)}>
      <Paper />
      <div style={{position: 'absolute', left: 200, width: 1520, top: 340 + (4 - Math.min(4, n)) * 30}}>
        {rows.map((r, i) => { const o = ease(f, show(i), 12); const hot = d.hot !== false && i === k && n > 1;
          return <div key={i} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: rh, padding: '0 36px', marginBottom: 10,
            borderBottom: `2px solid ${T.line}`, opacity: o, transform: `translateX(${(1 - o) * -30}px)`}}>
            <span style={{...F, fontWeight: 700, fontSize: fs, color: hot || n === 1 ? T.ink : T.ink2, whiteSpace: 'nowrap'}}>{r[0]}</span>
            {r[1] ? <span style={{...F, fontWeight: 800, fontSize: fs + 6, color: hot || n === 1 ? T.accent : T.ink, whiteSpace: 'nowrap', marginLeft: 40}}>{r[1]}</span> : null}
          </div>; })}
      </div>
    </TallyFrame>
  );
};

const Bars: React.FC<{s: CScene}> = ({s}) => {
  const d = s.data; const st = starts(s.lines);
  const at = (a?: number) => a == null ? 6 : a >= st.length ? st[st.length - 1] + s.lines[st.length - 1].frames / 2 : st[a] + 4;
  // 주황은 답 하나: 가장 흔한 색 막대는 회색, 다른 색(답) 막대만 주황(10/18 견본 방식)
  const raw = d.bars as [string, number, string, string, number?][]; const cnt: Record<string, number> = {}; raw.forEach((b) => { cnt[b[3]] = (cnt[b[3]] || 0) + 1; });
  const major = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a])[0]; const one = Object.keys(cnt).length === 1;
  const bars = raw.map(([label, value, valueText, c, a]) => ({label, value: Math.abs(value), valueText, color: one ? T.ink2 : c === major ? '#a3a8b0' : T.accent, start: at(a)}));
  const v = d.dir === 'v';
  return (
    <TallyFrame title={d.title} art={art(d.icon)} source={d.source} chapter={d.chapter} lines={tl(s.lines)}>
      <Paper />
      <TallyBars bars={bars} x={v ? 300 : 420} y={v ? 350 : 345} w={v ? 1320 : 1180} h={v ? 400 : 450} max={d.max} min={0} dir={v ? 'v' : 'h'} labelSize={v ? 44 : 46} valueSize={v ? 60 : 62} />
    </TallyFrame>
  );
};

const Grid: React.FC<{s: CScene}> = ({s}) => {   // 바닥난 6명: 3×2 칸
  const f = useCurrentFrame(); const d = s.data; const st = starts(s.lines); const cells: [string, string, number][] = d.cells;
  const k = lineAt(s.lines, f);
  return (
    <TallyFrame title={d.title} art={art(d.icon)} source={d.source} chapter={d.chapter} lines={tl(s.lines)}>
      <Paper />
      <div style={{position: 'absolute', left: 200, top: 330, width: 1520, display: 'flex', flexWrap: 'wrap', gap: 28}}>
        {cells.map(([a, b, ln], i) => { const o = ease(f, (st[ln] ?? 0) + 4 + (i % 5) * 6, 12); const lit = (d.lit as number[][])[k]?.includes(i);
          return <div key={i} style={{width: 488, height: 220, opacity: o,
            display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{...F, fontWeight: 800, fontSize: 92, color: lit ? T.accent : T.ink, lineHeight: 1.1}}>{a}</div>
            <div style={{...F, fontWeight: 700, fontSize: 42, color: T.ink2, marginTop: 6}}>{b}</div></div>; })}
      </div>
    </TallyFrame>
  );
};

const Ask: React.FC<{s: CScene}> = ({s}) => {   // 질문 카드
  // 11/28 PD: data.cells가 있으면 motion ChapterAsk(종이 결·질문+단서 칸, CC-1/motion.md) — 없으면 옛 카드(KOSPI-1 공개본 그대로)
  if (s.data.cells) return <AbsoluteFill><ChapterAsk {...(s.data as ChapterAskProps)} /><TallyCaption lines={tl(s.lines)} /></AbsoluteFill>;
  const f = useCurrentFrame(); const d = s.data; const o = ease(f, 2, 14); const z = bigSize(d.q, 1560, 112);
  return (
    <AbsoluteFill style={{background: T.ink}}>
      <style>{FONT_CSS}</style>
      <div style={{position: 'absolute', left: SAFE.left, top: 18, display: 'flex', alignItems: 'center', gap: 10}}>
        <Flame size={20} /><span style={{...F, fontWeight: 700, fontSize: 22, color: '#fff'}}>파이어맵</span></div>
      <div style={{position: 'absolute', left: 180, width: 1560, top: 250, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o, transform: `translateY(${(1 - o) * 24}px)`}}>
        <div style={{...F, fontWeight: 700, fontSize: 52, color: '#fff', background: T.accent, borderRadius: 14, padding: '6px 26px'}}>{d.n}</div>
        <div style={{...F, fontWeight: 800, fontSize: z, color: '#fff', marginTop: 40, lineHeight: 1.2, letterSpacing: -2, textAlign: 'center', wordBreak: 'keep-all', maxWidth: 1560}}>{d.q}</div>
        {d.from ? <div style={{...F, fontWeight: 600, fontSize: 32, color: T.dink3, marginTop: 40, textAlign: 'center', maxWidth: 1400, wordBreak: 'keep-all'}}>{d.from}</div> : null}
      </div>
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};

const List5: React.FC<{s: CScene}> = ({s}) => {   // 질문 다섯 줄
  const f = useCurrentFrame(); const d = s.data;
  return (
    <TallyFrame title={d.title} art={art(d.icon)} source={d.source} lines={tl(s.lines)}>
      <Paper />
      <div style={{position: 'absolute', left: 260, top: 268, width: 1400}}>
        {(d.items as string[]).map((t, i) => { const o = ease(f, 6 + i * 14, 12);
          return <div key={i} style={{display: 'flex', alignItems: 'center', gap: 24, height: 104, opacity: o, transform: `translateX(${(1 - o) * -24}px)`}}>
            <div style={{...F, fontWeight: 800, fontSize: 50, color: '#fff', background: T.accent, width: 74, height: 74, borderRadius: 37, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{i + 1}</div>
            <div style={{...F, fontWeight: 700, fontSize: 54, color: T.ink, whiteSpace: 'nowrap'}}>{t}</div></div>; })}
      </div>
    </TallyFrame>
  );
};

// ───────── 그림 장면(정우 씨·영호 씨·민수 씨) ─────────
const Pic: React.FC<{s: CScene; badge: string}> = ({s, badge}) => {
  if (!s.data.license) throw new Error('pic: license 칸 비었음');
  const f = useCurrentFrame(); const d = s.data; const z = interpolate(f, [0, s.frames], d.zoom || [1.0, 1.1], CL);
  const st = starts(s.lines); const ca = d.chipAt != null ? st[Math.min(d.chipAt, st.length - 1)] : 10; const co = ease(f, ca, 14);
  const q = d.quote ? ease(f, 6, 12) : 0;
  return (
    // 10/21 22시 PD: 지도·종이 판(inset·dark)은 바깥을 어둡게 — 종이 바탕 판↔종이 그림이 컷으로 안 잡혀 bgcheck '같은 판' 35초(한도 20)로 걸림. 글자·숫자는 그대로
    <AbsoluteFill style={{background: d.inset ? (d.dark ? '#16181c' : T.bg) : '#000', overflow: 'hidden'}}>
      <style>{FONT_CSS}</style>
      {d.inset ? /* 10/21 PD: 지도·종이 판(출처가 그림 안에 있음)은 줄여 위에 — 자막이 그림 아래 글자를 가리지 않게 */
        <div style={{position: 'absolute', left: (1920 - 1920 * d.inset) / 2, top: 40, width: 1920 * d.inset, height: 1080 * d.inset, overflow: 'visible'}}>{/* 10/27 visual: top 6→40·잘라 내지 않음 — 다가가기 끝에 그림 제목이 위 끝에서 잘림(새 심사관 못함) */}
          <div style={{width: '100%', height: '100%', transform: `scale(${z})`, transformOrigin: `${d.cx ?? 50}% ${d.cy ?? 45}%`}}>
            <Img src={staticFile(d.pic)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div></div>
      : <AbsoluteFill style={{transform: `scale(${z}) translateX(${interpolate(f, [0, s.frames], [0, d.pan || 0], CL)}px)`, transformOrigin: `${d.cx ?? 50}% ${d.cy ?? 40}%`, filter: d.gray ? 'grayscale(0.85)' : undefined}}>
        <Img src={staticFile(d.pic)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>}
      {d.inset ? null : <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(10,11,14,0.55) 0%, rgba(10,11,14,0) 30%)'}} />}
      {/* 10/27 visual: 종이 그림(inset)엔 '파이어맵' 글씨를 두지 않음 — 그림이 글씨를 덮어 '어맵'만 보임(새 심사관 2차 7줄 못함) */}
      {d.inset ? null : <div style={{position: 'absolute', left: SAFE.left, top: 18, display: 'flex', alignItems: 'center', gap: 10}}>
        <Flame size={20} /><span style={{...F, fontWeight: 700, fontSize: 22, color: d.inset && !d.dark ? T.ink : '#fff', textShadow: d.inset && !d.dark ? undefined : '0 0 3px #000, 0 0 3px #000, 0 1px 8px rgba(0,0,0,0.6)'}}>파이어맵</span>
        {(d.badge ?? badge) ? <div style={{...F, fontWeight: 700, fontSize: 22, color: T.ink, background: 'rgba(255,255,255,0.9)', borderRadius: 8, padding: '1px 10px', marginLeft: 8}}>{d.badge ?? badge}</div> : null}</div>}
      {d.license && !d.baked ? <div style={{position: 'absolute', right: 40, bottom: 18, ...F, fontWeight: 500, fontSize: 15, color: d.dark ? 'rgba(40,40,40,0.75)' : 'rgba(255,255,255,0.7)'}}>{d.license}</div> : null}
      {d.year ? <div style={{position: 'absolute', left: SAFE.left, top: 70, ...F, fontWeight: 800, fontSize: 104, lineHeight: 1.1, color: '#fff', background: 'rgba(16,17,20,0.82)', borderRadius: 20, padding: '4px 30px'}}>{d.year}</div> : null}
      {/* 12/18 채택안(썸네일과 같은 꼴): 둥근 흰 카드 대신 아래쪽 어두운 그라데이션 위 흰 글자, 왼쪽 정렬, 주황은 짧은 띠 한 곳 */}
      {d.chip ? <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(10,11,14,0.82) 0%, rgba(10,11,14,0.55) 28%, rgba(10,11,14,0) 62%)', opacity: co}} /> : null}
      {d.chip ? <div style={{position: 'absolute', left: SAFE.left, bottom: 250, maxWidth: 1400, opacity: co}}>
        <div style={{width: 72, height: 10, background: T.accent, marginBottom: 26}} />
        <div style={{...F, fontWeight: 800, fontSize: bigSize(d.chip[0], 1300, 104), color: '#fff', lineHeight: 1.1, whiteSpace: 'nowrap'}}>{d.chip[0]}</div>
        {d.chip[1] ? <div style={{...F, fontWeight: 700, fontSize: 44, color: '#fff', marginTop: 14, whiteSpace: 'nowrap'}}>{d.chip[1]}</div> : null}
        {/* 12/19 pd: 사진만으로 어딘지 모르는 컷은 장소 이름을 글자 아래에(54px 이상 — 코디네이터 12/19) */}
        {d.place ? <div style={{...F, fontWeight: 700, fontSize: 54, color: '#fff', marginTop: 18, whiteSpace: 'nowrap'}}>{d.place}</div> : null}</div> : null}
      {d.quote ? <div style={{position: 'absolute', left: SAFE.left, top: 600, opacity: q, transform: `scale(${0.9 + 0.1 * q})`, transformOrigin: 'left center',
        ...F, fontWeight: 800, fontSize: bigSize(d.quote, 1150, 104), color: T.ink, background: '#fff', borderRadius: 30, padding: '22px 44px', whiteSpace: 'nowrap', boxShadow: '0 12px 40px rgba(0,0,0,0.35)'}}>“{d.quote}”</div> : null}
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};

// motion 부품 판(10/18 motion): data.part 'loan' → LoanSteps, 'eq' → EqStack · 박자 = 줄 시작(tallyStarts)
// 11/8 motion: K-1 움직이는 판 셋 'over' DaysOver · 'cross' CrossOver · 'dots' SameDirDots — 재료 ep/K-1/motion_preview/k1_motion.json(voice.json 길이), k1props.py mo()가 붙임
// 12/9 motion: BD-1 'dongmap' DongMap(자체 동 칸 지도) · 'flow3' Flow3(분기 흐름선·창) — 재료 ep/BD-1/motion_preview/bd1_motion.json
const Mo: React.FC<{s: CScene}> = ({s}) => {
  const d = s.data; const L = tl(s.lines); const B: number[] = d.beats ?? tallyStarts(L);
  return (
    <TallyFrame title={d.title} sub={d.sub} source={d.source} chapter={d.chapter} lines={L} plain>
      {d.part === 'dongmap' ? <DongMap {...d.p} beats={B} /> : d.part === 'flow3' ? <Flow3 {...d.p} beats={B} /> : d.part === 'grid' ? <MonthGrid {...d.p} beats={B} /> : d.part === 'tiles' ? <TileMap {...d.p} beats={B} /> : d.part === 'ladder' ? <StageLadder {...d.p} beats={B} /> : d.part === 'rise' ? <RiseOver {...d.p} beats={B} /> : d.part === 'deals' ? <DealDots {...d.p} beats={B} /> : d.part === 'ends' ? <EndFlip {...d.p} beats={B} /> : d.part === 'race' || d.part === 'gap' ? <SumRace {...d.p} beats={B} /> : d.part === 'cap' ? <CapStop {...d.p} beats={B} /> : d.part === 'mean' ? <MeanPull {...d.p} beats={B} /> : d.part === 'blocks' ? <PayBlocks {...d.p} beats={B} /> : d.part === 'stairs' ? <RaiseStairs {...d.p} beats={B} /> : d.part === 'eq' ? <EqStack {...d.p} beats={B} /> : d.part === 'over' ? <DaysOver {...d.p} beats={B} /> : d.part === 'cross' ? <CrossOver {...d.p} beats={B} /> : d.part === 'dots' ? <SameDirDots {...d.p} beats={B} /> : <LoanSteps {...d.p} beats={B} />}
    </TallyFrame>
  );
};

// 12/18 v2.10 본 빌드: 지도 장면 둘 — 손품(sonpum, bd1s/Sonpum)·구역 지도 이동(tour, bd1s/Tour). 화면 글자는 전부 props(s.data.d) · 자막은 지도 출처 띠 위로 CREDIT_H만큼 올림
const CapLift: React.FC<{s: CScene}> = ({s}) => <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `translateY(-${CREDIT_H}px)`}}><TallyCaption lines={tl(s.lines)} /></div>;
const SonpumK: React.FC<{s: CScene}> = ({s}) => <AbsoluteFill><Sonpum d={s.data.d} beats={starts(s.lines)} total={s.frames} /><CapLift s={s} /></AbsoluteFill>;
const TourK: React.FC<{s: CScene}> = ({s}) => <AbsoluteFill><Tour d={s.data.d} beats={starts(s.lines)} total={s.frames} /><CapLift s={s} /></AbsoluteFill>;

// 12/18 채택안 그래프 부품(tokens.md): 흰 바탕·결론 제목·막대 0에서 — 글자는 bd1props bar()/gline()
const GfxK: React.FC<{s: CScene}> = ({s}) => <AbsoluteFill><GfxScene {...s.data} /><CapLift s={s} /></AbsoluteFill>;
const KIND: Record<string, React.FC<{s: CScene}>> = {gfx: GfxK, sonpum: SonpumK, tour: TourK, big: Big, pair: Pair, rows: Rows, bars: Bars, grid: Grid, ask: Ask, list5: List5, eq: Eq, live: Live, brand: Brand, mo: Mo, table: KTable as unknown as React.FC<{s: CScene}>};

// 글꼴(PD)을 다 받은 뒤 그린다 — 10/17 미리보기에서 숫자가 대체 글꼴로 찍힌 프레임이 섞였다(@font-face만으로는 렌더가 기다리지 않음)
const useFont = () => {
  const [h] = React.useState(() => delayRender('PD 글꼴'));
  React.useEffect(() => {
    Promise.all([['700', 'fonts/pd700.ttf'], ['500', 'fonts/pd500.ttf']].map(([w, u]) => new FontFace('PD', `url(${staticFile(u)})`, {weight: w}).load()))
      .then((fs) => { fs.forEach((x) => document.fonts.add(x)); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); });
  }, [h]);
};

// ───────── 고정 칸: 바닥나는 해 ─────────
const FloorBox: React.FC<{p: BD1Props}> = ({p}) => {
  const f = useCurrentFrame(); if (p.boxOn == null || f < p.boxOn || (p.boxOff != null && f >= p.boxOff)) return null;
  const o = ease(f, p.boxOn, 12); const flip = f >= (p.boxFlip ?? 1e9);
  return (
    <div style={{position: 'absolute', right: 56, top: 14, padding: '4px 18px', borderRadius: 12, background: flip ? T.accent : 'rgba(24,25,29,0.88)', opacity: o, display: 'flex', alignItems: 'baseline', gap: 12}}>
      <span style={{...F, fontWeight: 700, fontSize: 22, color: '#fff', whiteSpace: 'nowrap'}}>{p.boxLabel}</span>
      <span style={{...F, fontWeight: 700, fontSize: 32, color: flip ? '#fff' : '#FFD000', whiteSpace: 'nowrap'}}>{flip ? p.boxA : p.boxQ}</span>
    </div>
  );
};

// 소리(10/19 사장님 '화면 바뀔 때마다 휙 휙 소리 별로, 챕터 바뀔 때 띠링'): 휙 없음 · 장 카드에 띠링 · 답 열기에 펜 소리 — parts/human
const voiceLines = (p: BD1Props) => { const r: {at: number; audio: string; frames: number}[] = []; let a = 0; for (const s of p.scenes) { let b = a; for (const l of s.lines) { if (l.audio) r.push({at: b, audio: l.audio, frames: l.frames}); b += l.frames; } a += s.frames; } return r; };

// 10/19 PD(C2.tsx와 같은 수법): 렌더본 화면 관문(U5 같은 화면 8초 이하)에 판이 9~16.5초 16곳 걸림 — 5초 넘는 판·카드는 천천히 다가가기(1.00→1.03). 글자·숫자는 그대로
// 10/27 visual: 장 카드(ask) 1.08·중심 38%면 끝에서 왼쪽 위 '파이어맵' 글씨가 화면 위로 밀려 잘림(새 심사관 7줄 못함) → 1.05·중심 30%(글씨 y≈5, 아래 자막 안 잘림)
const Push: React.FC<{n: number; to?: number; origin?: string; children: React.ReactNode}> = ({n, to = 1.03, origin = '50% 38%', children}) => {
  const f = useCurrentFrame(); const z = interpolate(f, [0, n], [1, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: origin}}>{children}</AbsoluteFill>;
};

// 11/24 PD(benchmark-loop 11/24 ②2·SQ-1/motion.md): props에 strip이 있을 때만 오른쪽 위 상시 장 띠. 실사·어두운 판 구간(dark)은 흰 글자. KOSPI-1 공개본 json엔 strip이 없어 그대로.
const StripLayer: React.FC<{st: NonNullable<BD1Props['strip']>; mute?: [number, number][]}> = ({st, mute}) => {
  const f = useCurrentFrame();
  const dark = st.dark.some(([a, b]) => f >= a && f < b);
  if (st.hide && st.hide.some(([a, b]) => f >= a && f < b)) return null;   // 11/28 PD: ChapterAsk 구간엔 띠 없음(카드가 곧 장 이름, motion.md PD 할 일 3)
  return <ChapterStrip chapters={st.chapters} starts={st.starts} total={st.total} topic={st.topic ?? null} side={st.side ?? 'right'} dark={dark} top={st.top} fs={st.fs} mute={mute} />;
};
export const BD1: React.FC<BD1Props> = (p) => {
  useFont();
  let from = 0;
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      {askChapters(p.scenes, p.strip).map((s, i) => {   // ask 장면에 장 번호(ask.n) 채움
        const st = starts(s.lines); const K = KIND[s.kind];
        const el = <Sequence key={i} from={from} durationInFrames={s.frames}>
          {s.kind === 'pic' ? <Pic s={s} badge={p.badge} /> : s.kind === 'broll' ? <TallyBroll src={s.data.src} license={s.data.license} from={s.data.from} say={s.data.say} side={s.data.side} x={s.data.x} chapter={s.data.chapter} dim={s.data.dim} flip={s.data.flip} blur={s.data.blur} soft={s.data.soft} sayScale={s.data.sayScale} hi={s.data.hi} tag={s.data.tag} lines={tl(s.lines)} /> : K ? (s.kind !== 'live' && s.kind !== 'gfx' && s.kind !== 'sonpum' && s.kind !== 'tour' && !(s.kind === 'ask' && s.data.cells) && s.frames > 150 ? <Push n={s.frames} to={s.kind === 'ask' ? 1.05 : 1.03} origin={s.kind === 'ask' ? '50% 30%' : undefined}><K s={s} /></Push> : <K s={s} />) : null}
          {s.lines.map((l, j) => l.audio ? <Sequence key={j} from={st[j]} durationInFrames={l.frames}><Audio src={staticFile(l.audio)} /></Sequence> : null)}
          <SfxTrack list={sfxPlan(p.scenes, i)} />
        </Sequence>;
        const lead = i > 0 && isChapter(s) ? <Sequence key={'c' + i} from={from - CH_PRE} durationInFrames={CH_PRE}><Freeze frame={0}>{K ? <K s={s} /> : null}</Freeze><Chime at={0} /></Sequence> : null;
        from += s.frames; return lead ? [el, lead] : el;
      })}
      <DuckedMusic lines={voiceLines(p)} />
      <FloorBox p={p} />
      {p.strip ? <StripLayer st={p.strip} mute={gfxSpans(p.scenes)} /> : null}
    </AbsoluteFill>
  );
};
