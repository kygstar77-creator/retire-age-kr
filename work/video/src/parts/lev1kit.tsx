// LEV-1 판(12/18 v2.1) — 옛 종이 판 PNG 22장 대신. 글자는 전부 props(data)에서 온다: 이 파일엔 화면 글자를 박지 않는다(lfrender text가 props로 본다).
// 재료 work/video/lev1.json ← ep/LEV-1/lev1props.py(+ lev1data.py). 견본 ep/LEV-1/sample_1218(카드 3장·손품 화면)과 같은 생김새:
// 바탕 T.bg · 흰 카드(모서리 20, 그림자·테두리 없음) · 주황은 판마다 핵심 숫자 하나(on) · 내림 파랑. 로고·앱 화면 복사 없음.
// 박자: 항목의 at = 그 장면 안 몇 번째 말 줄에서 나오나(+late 프레임). 자막은 TallyCaption(아래 56px) — 판은 y 890 위에서 끝난다.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {T, F, FONT_CSS, CL} from './fm';
import {TallyCaption, TallyLine} from '../motion/TallyFrame';

type CLine = {text: string; audio: string | null; frames: number; cap?: string | null};
type CScene = {kind: string; lines: CLine[]; frames: number; data: any};
const GREY = '#d1d6db', TRACK = '#f2f4f6', MUTE = T.ink3, DOWN = '#3182f6', BAND = '#fff1e8', SOFTB = '#eef4ff';
const CARD = {x: 96, y: 120, w: 1728, h: 770};
const out = Easing.out(Easing.cubic);
const starts = (ls: CLine[]) => { const o: number[] = []; let a = 0; for (const l of ls) { o.push(a); a += l.frames; } return o; };
const tl = (ls: CLine[]): TallyLine[] => ls.map(l => ({text: l.text.replace(/^"|"$/g, ''), frames: l.frames, cap: l.cap ?? null}));
const emW = (t: string) => [...(t || '')].reduce((a, c) => a + (/[\uAC00-\uD7A3]/.test(c) ? 1 : c === ' ' ? 0.28 : /[.,·:]/.test(c) ? 0.3 : /[A-Z]/.test(c) ? 0.68 : 0.6), 0);
const fit = (t: string, room: number, max: number, min = 18) => Math.max(min, Math.min(max, Math.floor(room / Math.max(0.5, emW(t)))));
const colOf = (c?: string) => c === 'accent' ? T.accent : c === 'grey' ? GREY : c === 'ink2' ? T.ink2 : T.ink;

const useBeat = (s: CScene) => {
  const f = useCurrentFrame(); const st = starts(s.lines);
  const at = (k = 0, late = 0) => (st[Math.min(Math.max(0, k), st.length - 1)] ?? 0) + (k > 0 ? 4 : 8) + late;
  const show = (k?: number, late = 0, d = 16) => interpolate(f, [at(k ?? 0, late), at(k ?? 0, late) + d], [0, 1], {...CL, easing: out});
  return {f, show, at};
};

const Chips: React.FC<{s: CScene; x?: number; y?: number}> = ({s, x = 48, y = CARD.h - 96}) => {
  const {show} = useBeat(s); const cs: any[] = s.data.chips || [];
  if (!cs.length) return null;
  return (
    <div style={{position: 'absolute', left: x, top: y, right: 48, display: 'flex', gap: 14, flexWrap: 'nowrap'}}>
      {cs.map((c, i) => { const o = show(c.at, c.late || 0); return o <= 0 ? null : (
        <div key={i} style={{opacity: o, transform: `translateY(${(1 - o) * 14}px)`, background: TRACK, borderRadius: 12, padding: '10px 22px', ...F, fontWeight: 700, fontSize: fit(c.txt, 760, 32), color: T.ink, whiteSpace: 'nowrap'}}>{c.txt}</div>); })}
    </div>
  );
};

const Frame: React.FC<{s: CScene; children: React.ReactNode; bare?: boolean}> = ({s, children, bare}) => {
  const {f} = useBeat(s); const d = s.data; const o = interpolate(f, [0, 10], [0, 1], CL);
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      {d.title ? <div style={{position: 'absolute', left: CARD.x, top: 40, opacity: o, ...F, fontWeight: 700, fontSize: fit(d.title, 1300, 44), color: T.ink, whiteSpace: 'nowrap', letterSpacing: -1}}>{d.title}</div> : null}
      {bare ? children : <div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, background: T.surface, borderRadius: 20, overflow: 'hidden'}}>{children}</div>}
      {d.source ? <div style={{position: 'absolute', left: CARD.x, top: 902, width: 1728, ...F, fontWeight: 500, fontSize: fit(d.source, 1728, 24, 16), color: MUTE, whiteSpace: 'nowrap'}}>{d.source}</div> : null}
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};

// ───────── 선 그림(로그·보통) ─────────
type Ser = {name: string; pts: number[][]; color?: string; w?: number; end?: string; at?: number};
const LineChart: React.FC<{s: CScene; d: any; box: {x: number; y: number; w: number; h: number}; endRoom?: number; small?: boolean}> = ({s, d, box, endRoom = 220, small}) => {
  const {f, show} = useBeat(s);
  const ser: Ser[] = d.series; const [x0, x1] = d.xr; const all = ser.flatMap(q => q.pts.map(p => p[1]));
  const lg = !!d.log; const yr = d.yr || [Math.min(...all), Math.max(...all)];
  const yv = (v: number) => lg ? Math.log10(Math.max(v, 1e-6)) : Math.min(v, yr[1]);
  const [a, b] = lg ? [yv(yr[0]) - 0.05, yv(yr[1]) + 0.08] : [yr[0], yr[1]];
  const W = box.w - endRoom, H = box.h - 50;
  const X = (x: number) => ((x - x0) / (x1 - x0)) * W, Y = (v: number) => H - ((yv(v) - a) / (b - a)) * H;
  const draw = interpolate(f, [4, 46], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const fs = small ? 22 : 26;
  return (
    <svg width={box.w} height={box.h} style={{position: 'absolute', left: box.x, top: box.y, overflow: 'visible'}}>
      <defs><clipPath id={`lc${box.x}${box.y}`}><rect x={-10} y={-40} width={W * draw + 10} height={H + 80} /></clipPath></defs>
      {d.fade ? <g><rect x={0} y={0} width={X(d.fade.x1)} height={H} fill={T.bg} />
        <text x={10} y={30} style={{...F, fontWeight: 500, fontSize: small ? 20 : 22}} fill={MUTE}>{d.fade.txt}</text></g> : null}
      {(d.bands || []).map((bd: any, i: number) => { const o = show(bd.at, 0); return <g key={i} opacity={o}>
        <rect x={X(bd.x0)} y={0} width={X(bd.x1) - X(bd.x0)} height={H} fill={bd.soft ? SOFTB : BAND} />
        <text x={bd.soft ? X(bd.x0) + 16 : (X(bd.x0) + X(bd.x1)) / 2} y={bd.soft ? H - 20 : 36} textAnchor={bd.soft ? 'start' : 'middle'} style={{...F, fontWeight: 700, fontSize: 28}} fill={bd.soft ? DOWN : T.accent}>{bd.txt}</text></g>; })}
      {d.base ? <g><line x1={0} x2={W} y1={Y(d.base.y)} y2={Y(d.base.y)} stroke={MUTE} strokeWidth={2} strokeDasharray="8 8" />
        <text x={-12} y={Y(d.base.y) + 8} textAnchor="end" style={{...F, fontWeight: 700, fontSize: fs - 2}} fill={MUTE}>{d.base.txt}</text></g> : null}
      <line x1={0} x2={W} y1={H} y2={H} stroke={T.ink} strokeWidth={2} />
      {(d.xticks || []).map((yr0: number) => <text key={yr0} x={X(Math.max(yr0, x0))} y={H + 34} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: fs - 4}} fill={MUTE}>{yr0}</text>)}
      <g clipPath={`url(#lc${box.x}${box.y})`}>
        {ser.map((q, i) => <polyline key={i} points={q.pts.map(p => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ')} fill="none" stroke={colOf(q.color)} strokeWidth={q.w || 4} strokeLinejoin="round" strokeLinecap="round" />)}
      </g>
      {(d.marks || []).map((m: any, i: number) => { const o = show(m.at, 20); const px = X(m.x), py = Y(m.y); const right = m.side ? m.side === 'right' : px < W * 0.6;
        const nx = d.markSolo ? (d.marks as any[]).map(q => q.at).filter((a: number) => a > m.at).sort((a: number, b: number) => a - b)[0] : undefined; const to = nx === undefined ? 1 : 1 - show(nx, 20); return <g key={i} opacity={o}>
        <circle cx={px} cy={py} r={9} fill={colOf(m.color || 'ink')} stroke="#fff" strokeWidth={3} />
        {m.ly !== undefined ? <line x1={px} y1={py - 12} x2={px} y2={Y(m.ly) + 10} stroke={MUTE} strokeWidth={2} opacity={to} /> : null}
        <text x={m.ly !== undefined ? px : right ? px + 16 : px - 16} y={m.ly !== undefined ? Y(m.ly) : py - 16} textAnchor={right ? 'start' : 'end'} style={{...F, fontWeight: 700, fontSize: fs}} opacity={to} fill={m.color === 'accent' ? T.accent : T.ink2}>{m.txt}</text></g>; })}
      {ser.map((q, i) => { if (!q.end) return null; const o = show(q.at ?? 0, q.at ? 0 : 40); const p = q.pts[q.pts.length - 1];
        const ys = ser.map(r => Y(r.pts[r.pts.length - 1][1])); let yy = Y(p[1]);
        ys.forEach((o2, j) => { if (j < i && Math.abs(o2 - yy) < 56) yy = o2 - 56; });
        return <g key={'e' + i} opacity={o}>
          <circle cx={X(p[0])} cy={Y(p[1])} r={8} fill={colOf(q.color)} />
          <text x={W + 22} y={yy - 2} style={{...F, fontWeight: 700, fontSize: fs + 6}} fill={q.color === 'accent' ? T.accent : T.ink}>{q.end}</text>
          <text x={W + 22} y={yy + 26} style={{...F, fontWeight: 500, fontSize: fs - 6}} fill={MUTE}>{q.name}</text></g>; })}
    </svg>
  );
};

// ───────── 막대 ─────────
const VBars: React.FC<{s: CScene; bars: any[]; box: {x: number; y: number; w: number; h: number}; neg?: boolean; nfs?: number}> = ({s, bars, box, neg, nfs = 56}) => {
  const {show} = useBeat(s); const max = Math.max(...bars.map(b => b.v), 1e-9);
  const n = bars.length, bw = Math.min(240, (box.w - (n - 1) * 80) / n), gap = (box.w - n * bw) / Math.max(1, n - 1 || 1);
  const H = box.h - 190;
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h}}>
      {bars.map((b, i) => { const p = show(b.at ?? 0, i * 6, 26); const h = Math.max(b.v > 0 ? 8 : 0, (b.v / max) * H * p); const x = n === 1 ? (box.w - bw) / 2 : i * (bw + gap);
        const c = b.on ? T.accent : GREY; const tc = b.on ? T.accent : neg ? DOWN : T.ink2;
        return <React.Fragment key={i}>
          {neg ? <>
            <div style={{position: 'absolute', left: x, top: 96, width: bw, height: h, background: c, borderRadius: '0 0 16px 16px'}} />
            <div style={{position: 'absolute', left: x - 60, width: bw + 120, top: 96 + h + 10, textAlign: 'center', opacity: p, ...F, fontWeight: 700, fontSize: nfs, color: tc, whiteSpace: 'nowrap'}}>{b.txt}</div>
            <div style={{position: 'absolute', left: x - 80, width: bw + 160, top: 28, textAlign: 'center', ...F, fontWeight: 700, fontSize: fit(b.name, bw + 160, 32), color: T.ink, whiteSpace: 'nowrap'}}>{b.name}</div>
          </> : <>
            <div style={{position: 'absolute', left: x, top: 90 + H - h, width: bw, height: h, background: c, borderRadius: '16px 16px 0 0'}} />
            <div style={{position: 'absolute', left: x - 60, width: bw + 120, top: 90 + H - h - nfs - 18, textAlign: 'center', opacity: p, ...F, fontWeight: 700, fontSize: nfs, color: tc, whiteSpace: 'nowrap'}}>{b.txt}</div>
            <div style={{position: 'absolute', left: x - 90, width: bw + 180, top: 90 + H + 18, textAlign: 'center', ...F, fontWeight: 700, fontSize: fit(b.name, bw + 180, 32), color: T.ink, whiteSpace: 'nowrap'}}>{b.name}</div>
          </>}
        </React.Fragment>; })}
      {neg ? <div style={{position: 'absolute', left: -20, right: -20, top: 94, height: 3, background: T.ink}} /> : <div style={{position: 'absolute', left: -20, right: -20, top: 90 + H, height: 3, background: T.ink}} />}
    </div>
  );
};

const HBars: React.FC<{s: CScene; rows: any[]; box: {x: number; y: number; w: number; h: number}; nameW: number; max?: number; fs?: number}> = ({s, rows, box, nameW, max, fs = 34}) => {
  const {show} = useBeat(s); const m = max ?? Math.max(...rows.map(r => r.v));
  const gap = box.h / rows.length, bh = Math.min(56, gap * 0.46), valW = 200, trackW = box.w - nameW - valW - 24;
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h}}>
      {rows.map((r, i) => { const p = show(r.at ?? 0, (r.at ?? 0) === 0 ? i * 5 : 0, 24); const y = i * gap + (gap - bh) / 2;
        return <React.Fragment key={i}>
          <div style={{position: 'absolute', left: 0, width: nameW - 20, top: y, height: bh, display: 'flex', alignItems: 'center', ...F, fontWeight: r.on ? 700 : 500, fontSize: fit(r.name, nameW - 20, fs), color: r.on ? T.ink : T.ink2, whiteSpace: 'nowrap'}}>{r.name}</div>
          <div style={{position: 'absolute', left: nameW, top: y, width: trackW, height: bh, background: TRACK, borderRadius: bh / 2}} />
          <div style={{position: 'absolute', left: nameW, top: y, width: Math.max(r.v > 0 ? bh : 0, (r.v / m) * trackW * p), height: bh, background: r.on ? T.accent : GREY, borderRadius: bh / 2}} />
          <div style={{position: 'absolute', left: nameW + trackW + 24, top: y, height: bh, display: 'flex', alignItems: 'center', opacity: p, ...F, fontWeight: 700, fontSize: fs + 4, color: r.on ? T.accent : T.ink2, whiteSpace: 'nowrap'}}>{r.txt}</div>
        </React.Fragment>; })}
    </div>
  );
};

// ───────── 판 종류 ─────────
const Card: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const d = s.data; const v = d.viz; const o = show(0, 0);
  const bigFs = fit((d.pre || '') + d.big + (d.unit || ''), 820, 200);
  return (
    <Frame s={s}>
      <div style={{position: 'absolute', left: 80, top: 0, bottom: 60, width: 820, display: 'flex', flexDirection: 'column', justifyContent: 'center', opacity: o}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 16, whiteSpace: 'nowrap', ...F, fontWeight: 700, color: T.accent}}>
          {d.pre ? <span style={{fontSize: Math.round(bigFs * 0.34)}}>{d.pre}</span> : null}
          <span style={{fontSize: bigFs, lineHeight: 1, letterSpacing: -4}}>{d.big}</span>
          {d.unit ? <span style={{fontSize: Math.round(bigFs * 0.55)}}>{d.unit}</span> : null}
        </div>
        {(d.label || []).map((t: string, i: number) => <div key={i} style={{...F, fontWeight: 500, fontSize: fit(t, 820, 42), lineHeight: '60px', color: T.ink, marginTop: i ? 0 : 30, whiteSpace: 'nowrap'}}>{t}</div>)}
      </div>
      {v.type === 'vbars' ? <VBars s={s} bars={v.bars} box={{x: 1000, y: 60, w: 640, h: 600}} nfs={44} /> : null}
      {v.type === 'hbars' ? <>
        <div style={{position: 'absolute', left: 980, top: 70, ...F, fontWeight: 500, fontSize: 24, color: MUTE}}>{v.head}</div>
        <HBars s={s} rows={v.rows} box={{x: 980, y: 110, w: 700, h: 500}} nameW={110} max={v.max} fs={30} />
        <div style={{position: 'absolute', left: 1090, top: 620, ...F, fontWeight: 500, fontSize: 22, color: MUTE}}>{v.tail}</div></> : null}
      {v.type === 'lines' ? <LineChart s={s} d={v} box={{x: 1040, y: 90, w: 640, h: 560}} endRoom={190} small /> : null}
      <Chips s={s} x={80} />
    </Frame>
  );
};

const Line: React.FC<{s: CScene}> = ({s}) => (
  <Frame s={s}>
    <LineChart s={s} d={s.data} box={{x: 160, y: 70, w: 1500, h: 560}} />
    {s.data.note ? <div style={{position: 'absolute', left: 160, top: 668, ...F, fontWeight: 700, fontSize: 30, color: T.ink2}}>{s.data.note}</div> : null}
    <Chips s={s} x={160} />
  </Frame>
);

const Eq: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const d = s.data; const steps: string[] = d.steps; const n = steps.length;
  const nameW = 340, ansW = 300, cw = (CARD.w - 120 - nameW - ansW) / n;
  return (
    <Frame s={s}>
      {steps.map((t, j) => <div key={j} style={{position: 'absolute', left: 60 + nameW + j * cw, width: cw, top: 70, textAlign: 'center', ...F, fontWeight: 700, fontSize: fit(t, cw - 20, 34), color: T.ink2, whiteSpace: 'nowrap'}}>{t}</div>)}
      {d.rows.map((r: any, i: number) => { const y = 170 + i * 190; const o = show(r.at, (r.late || 0) + (n - 1) * 10);
        return <React.Fragment key={i}>
          <div style={{position: 'absolute', left: 60, top: y, height: 130, width: nameW, display: 'flex', alignItems: 'center', ...F, fontWeight: 700, fontSize: fit(r.name, nameW - 20, 40), color: T.ink}}>{r.name}</div>
          {steps.map((_, j) => { const v = r.vals[j]; const oj = j === 0 ? 1 : show(r.at, (j - 1) * 10, 10);
            return <div key={j} style={{position: 'absolute', left: 60 + nameW + j * cw + 14, top: y, width: cw - 28, height: 130, background: TRACK, borderRadius: 20, display: 'flex', alignItems: 'center', justifyContent: 'center', ...F, fontWeight: 700, fontSize: 56, color: T.ink, opacity: v ? Math.max(0.0, oj) : 1}}>{v || ''}</div>; })}
          <div style={{position: 'absolute', left: 60 + nameW + n * cw + 20, top: y, width: ansW - 20, height: 130, display: 'flex', alignItems: 'center', ...F, fontWeight: 700, fontSize: fit(r.ans, ansW - 20, 84), color: r.on ? T.accent : T.ink, opacity: o, transform: `scale(${0.85 + 0.15 * o})`, transformOrigin: 'left center'}}>{r.ans}</div>
          {o <= 0 ? <div style={{position: 'absolute', left: 60 + nameW + n * cw + 20, top: y, height: 130, display: 'flex', alignItems: 'center', ...F, fontWeight: 700, fontSize: 84, color: GREY}}>?</div> : null}
        </React.Fragment>; })}
      <Chips s={s} x={60 + nameW} />
    </Frame>
  );
};

const VBarsBoard: React.FC<{s: CScene}> = ({s}) => (
  <Frame s={s}>
    <VBars s={s} bars={s.data.bars} box={{x: s.data.bars.length > 2 ? 360 : 520, y: 40, w: s.data.bars.length > 2 ? 1000 : 680, h: 580}} neg={s.data.neg} />
    {s.data.note ? <div style={{position: 'absolute', right: 48, top: 36, ...F, fontWeight: 500, fontSize: 24, color: MUTE}}>{s.data.note}</div> : null}
    <Chips s={s} />
  </Frame>
);

const HBarsBoard: React.FC<{s: CScene}> = ({s}) => (
  <Frame s={s}><HBars s={s} rows={s.data.rows} box={{x: 80, y: 60, w: 1560, h: 520}} nameW={520} fs={38} /><Chips s={s} x={80} /></Frame>
);

const Groups: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const d = s.data; const max = Math.max(...d.groups.flatMap((g: any) => g.bars.map((b: any) => b.v)));
  const tw = 1060;
  return (
    <Frame s={s}>
      <div style={{position: 'absolute', left: 80, top: 44, display: 'flex', gap: 40}}>
        {d.legend.map((t: string, i: number) => <div key={i} style={{display: 'flex', alignItems: 'center', gap: 12, ...F, fontWeight: 500, fontSize: 28, color: T.ink2}}>
          <div style={{width: 28, height: 28, borderRadius: 8, background: i ? T.ink2 : GREY}} />{t}</div>)}
      </div>
      {d.groups.map((g: any, gi: number) => { const big = !!g.big; const y0 = 140 + gi * 260; const bh = big ? 64 : 48;
        return <React.Fragment key={gi}>
          <div style={{position: 'absolute', left: 80, top: y0 + 20, ...F, fontWeight: 700, fontSize: big ? 44 : 36, color: T.ink}}>{g.name}</div>
          {g.bars.map((b: any, bi: number) => { const p = show(b.at ?? 0, 0, 24); const y = y0 + bi * (bh + 22);
            return <React.Fragment key={bi}>
              <div style={{position: 'absolute', left: 360, top: y, width: tw, height: bh, background: TRACK, borderRadius: bh / 2}} />
              <div style={{position: 'absolute', left: 360, top: y, width: (b.v / max) * tw * p, height: bh, background: b.on ? T.accent : bi ? T.ink2 : GREY, borderRadius: bh / 2}} />
              <div style={{position: 'absolute', left: 360 + tw + 24, top: y, height: bh, display: 'flex', alignItems: 'center', opacity: p, ...F, fontWeight: 700, fontSize: big ? 52 : 40, color: b.on ? T.accent : T.ink2}}>{b.txt}</div>
            </React.Fragment>; })}
        </React.Fragment>; })}
      <Chips s={s} x={80} />
    </Frame>
  );
};

const Table: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const d = s.data; const nc = d.cols.length; const c0 = 360, cw = (CARD.w - 160 - c0) / (nc - 1);
  return (
    <Frame s={s}>
      {d.cols.map((t: string, j: number) => j ? <div key={j} style={{position: 'absolute', left: 80 + c0 + (j - 1) * cw, width: cw - 40, top: 60, textAlign: 'right', ...F, fontWeight: 700, fontSize: 32, color: MUTE}}>{t}</div> : null)}
      {d.rows.map((r: any, i: number) => { const y = 140 + i * 150; const o = show(r.at, i * 5);
        return <div key={i} style={{opacity: o}}>
          <div style={{position: 'absolute', left: 80, right: 80, top: y, height: 2, background: T.line}} />
          <div style={{position: 'absolute', left: 80, top: y + 30, ...F, fontWeight: 700, fontSize: 52, color: T.ink}}>{r.k}</div>
          {r.v.map((t: string, j: number) => <div key={j} style={{position: 'absolute', left: 80 + c0 + j * cw, width: cw - 40, top: y + 30, textAlign: 'right', ...F, fontWeight: 700, fontSize: 60, color: r.on && j === r.v.length - 1 ? T.accent : j === r.v.length - 1 ? T.ink : T.ink2, whiteSpace: 'nowrap'}}>{t}</div>)}
        </div>; })}
    </Frame>
  );
};

const Three: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const cols = s.data.cols; const w = (CARD.w - 96 - 2 * 40) / 3;
  return (
    <Frame s={s}>
      {cols.map((c: any, i: number) => { const o = show(0, i * 14); return (
        <div key={i} style={{position: 'absolute', left: 48 + i * (w + 40), top: 80, width: w, height: 560, background: T.bg, borderRadius: 20, opacity: o, transform: `translateY(${(1 - o) * 20}px)`,
          display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: 20}}>
          <div style={{...F, fontWeight: 700, fontSize: 36, color: MUTE}}>{c.when}</div>
          <div style={{...F, fontWeight: 700, fontSize: fit(c.big, w - 60, 96), color: T.accent, whiteSpace: 'nowrap'}}>{c.big}</div>
          <div style={{...F, fontWeight: 500, fontSize: fit(c.sub, w - 60, 34), color: T.ink2, whiteSpace: 'nowrap'}}>{c.sub}</div>
        </div>); })}
    </Frame>
  );
};

const Sentence: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const d = s.data;
  return (
    <Frame s={s}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: 36}}>
        <div style={{...F, fontWeight: 700, fontSize: fit(d.text, 1500, 104), color: T.ink, opacity: show(0, 0)}}>{d.text}</div>
        <div style={{...F, fontWeight: 700, fontSize: fit(d.sub, 1400, 56), color: T.accent, opacity: show(0, 30)}}>{d.sub}</div>
      </div>
    </Frame>
  );
};

const Dots: React.FC<{s: CScene}> = ({s}) => {
  const {show, f, at} = useBeat(s); const d = s.data; const cell = 34, g = 8;
  return (
    <Frame s={s}>
      {d.grids.map((gr: any, gi: number) => { const x0 = 140 + gi * 820; const o = show(gr.at, 0); const fill = Math.round(gr.v);
        const n = Math.round(interpolate(f, [at(gr.at), at(gr.at) + 40], [0, fill], CL));
        return <div key={gi} style={{opacity: Math.max(0.25, o)}}>
          <div style={{position: 'absolute', left: x0, top: 50, display: 'flex', alignItems: 'baseline', gap: 20}}>
            <div style={{...F, fontWeight: 700, fontSize: 36, color: T.ink2}}>{gr.lab}</div>
            <div style={{...F, fontWeight: 700, fontSize: 64, color: gr.on ? T.accent : T.ink}}>{gr.txt}</div>
          </div>
          {Array.from({length: 100}, (_, k) => <div key={k} style={{position: 'absolute', left: x0 + (k % 10) * (cell + g), top: 150 + Math.floor(k / 10) * (cell + g), width: cell, height: cell, borderRadius: cell / 2,
            background: k < n ? (gr.on ? T.accent : T.ink2) : '#e5e8eb'}} />)}
        </div>; })}
      {d.note ? <div style={{position: 'absolute', right: 48, top: 36, ...F, fontWeight: 500, fontSize: 24, color: MUTE}}>{d.note}</div> : null}
    </Frame>
  );
};

const Rows: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const d = s.data; const n = d.rows.length; const big = !!d.big;
  const h = Math.min(big ? 190 : 160, 640 / n), kW = big ? 360 : 520;
  return (
    <Frame s={s}>
      {d.rows.map((r: any, i: number) => { const y = 60 + i * h; const o = show(r.at, i * 6);
        return <div key={i} style={{opacity: o, transform: `translateX(${(1 - o) * 30}px)`}}>
          {i ? <div style={{position: 'absolute', left: 80, right: 80, top: y, height: 2, background: T.line}} /> : null}
          <div style={{position: 'absolute', left: 80, top: y, height: h, width: kW - 30, display: 'flex', alignItems: 'center', ...F, fontWeight: 700, fontSize: fit(r.k, kW - 30, big ? 80 : 36), color: big ? (r.on ? T.accent : T.ink) : T.ink2, whiteSpace: 'nowrap'}}>{r.k}</div>
          <div style={{position: 'absolute', left: 80 + kW, top: y, height: h, right: 80, display: 'flex', alignItems: 'center', ...F, fontWeight: 700, fontSize: fit(r.v, CARD.w - 160 - kW, big ? 60 : 46), color: !big && r.on ? T.accent : T.ink, whiteSpace: 'nowrap'}}>{r.v}</div>
        </div>; })}
    </Frame>
  );
};

const TwoCol: React.FC<{s: CScene}> = ({s}) => {
  const {show} = useBeat(s); const w = (CARD.w - 96 - 40) / 2;
  return (
    <Frame s={s}>
      {s.data.cols.map((c: any, i: number) => { const o = show(c.at ?? 0, 0); return (
        <div key={i} style={{position: 'absolute', left: 48 + i * (w + 40), top: 60, width: w, height: 600, background: T.bg, borderRadius: 20, opacity: c.off ? 0.5 + 0.1 * o : Math.max(0.35, o),
          display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: '0 60px', boxSizing: 'border-box', gap: 30}}>
          <div style={{...F, fontWeight: 700, fontSize: fit(c.h, w - 120, 60), color: c.off ? MUTE : T.ink}}>{c.h}</div>
          <div style={{...F, fontWeight: 500, fontSize: fit(c.b, w - 120, 38), color: c.off ? MUTE : T.ink2, opacity: o}}>{c.b}</div>
        </div>); })}
    </Frame>
  );
};

// ───────── 손품 화면: TQQQ 정보 칸(견본 s4_sonpum) ─────────
const Sonpum: React.FC<{s: CScene}> = ({s}) => {
  const {f, show} = useBeat(s); const d = s.data; const c = d.chart; const u = d.under;
  const x0 = 2010.11, x1 = 2027.0, W = 960, H = 290, L = 100;
  const X = (x: number) => L + ((x - x0) / (x1 - x0)) * W;
  const vmax = Math.max(...c.pts.map((p: number[]) => p[1])) * 1.08; const Y = (v: number) => H - (v / vmax) * H;
  const draw = interpolate(f, [4, 50], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const UH = 150; const UY = (p: number) => (-p) * UH;
  const end = c.pts[c.pts.length - 1]; const bo = show(0, 50);
  const panel = (x: number, w: number, ch: React.ReactNode) => <div style={{position: 'absolute', left: x, top: 56, width: w, height: 834, background: T.surface, borderRadius: 20}}>{ch}</div>;
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      {panel(32, 1148, <>
        <div style={{position: 'absolute', left: 40, top: 28, display: 'flex', alignItems: 'center', gap: 16}}>
          <div style={{...F, fontWeight: 700, fontSize: 56, color: T.ink}}>{d.name}</div>
          {d.tags.map((t: string) => <div key={t} style={{...F, fontWeight: 700, fontSize: 22, color: T.accent, background: BAND, borderRadius: 8, padding: '4px 14px'}}>{t}</div>)}
        </div>
        <div style={{position: 'absolute', left: 42, top: 108, ...F, fontWeight: 500, fontSize: 22, color: MUTE}}>{d.desc}</div>
        <div style={{position: 'absolute', left: 40, top: 142, display: 'flex', alignItems: 'baseline', gap: 12}}>
          <div style={{...F, fontWeight: 700, fontSize: 56, color: T.ink}}>{d.price}</div>
          <div style={{...F, fontWeight: 500, fontSize: 22, color: MUTE}}>{d.priceSub}</div>
        </div>
        <div style={{position: 'absolute', left: 40, top: 222, display: 'flex', gap: 8}}>
          {d.tabs.map((t: string, i: number) => <div key={t} style={{...F, fontWeight: 700, fontSize: 20, padding: '6px 18px', borderRadius: 19, background: i === d.tab ? T.ink : TRACK, color: i === d.tab ? '#fff' : T.ink2}}>{t}</div>)}
        </div>
        <div style={{position: 'absolute', right: 40, top: 232, ...F, fontWeight: 500, fontSize: 18, color: MUTE}}>{c.unit}</div>
        <svg width={1148} height={600} style={{position: 'absolute', left: 0, top: 280, overflow: 'visible'}}>
          <defs><clipPath id="sonclip"><rect x={0} y={-20} width={L + W * draw} height={600} /></clipPath></defs>
          <g opacity={bo}><rect x={X(c.band[0])} y={0} width={X(c.band[1]) - X(c.band[0])} height={H} fill={SOFTB} />
            <text x={(X(c.band[0]) + X(c.band[1])) / 2} y={30} textAnchor="middle" style={{...F, fontWeight: 700, fontSize: 26}} fill={DOWN}>{c.bandTxt}</text>
            <text x={(X(c.band[0]) + X(c.band[1])) / 2} y={58} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: 18}} fill={DOWN}>{c.bandSub}</text></g>
          <line x1={L} x2={L + W} y1={H} y2={H} stroke={T.ink} strokeWidth={2} />
          {c.xticks.map((y: number) => <text key={y} x={X(Math.max(y, x0))} y={H + 28} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: 18}} fill={MUTE}>{y}</text>)}
          <g clipPath="url(#sonclip)"><polyline points={c.pts.map((p: number[]) => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ')} fill="none" stroke={T.ink} strokeWidth={3} strokeLinejoin="round" /></g>
          <g opacity={show(0, 46)}><circle cx={X(end[0])} cy={Y(end[1])} r={8} fill={T.accent} /><text x={X(end[0]) + 14} y={Y(end[1]) + 9} style={{...F, fontWeight: 700, fontSize: 26}} fill={T.accent}>{c.end}</text></g>
          <g transform={`translate(0, ${H + 70})`}>
            <text x={40} y={0} style={{...F, fontWeight: 700, fontSize: 24}} fill={T.ink}>{u.title}</text>
            <text x={40 + 130} y={0} style={{...F, fontWeight: 500, fontSize: 18}} fill={MUTE}>{u.sub}</text>
            <g transform="translate(0, 30)" clipPath="url(#sonclip)">
              <polygon points={[`${L},0`, ...u.pts.map((p: number[]) => `${X(p[0]).toFixed(1)},${UY(p[1]).toFixed(1)}`), `${L + W},0`].join(' ')} fill="#cfe0fd" />
              <line x1={L} x2={L + W} y1={0} y2={0} stroke={T.ink} strokeWidth={2} />
            </g>
            <text x={X(u.lowAt) + 12} y={30 + UY(-0.817) + 6} style={{...F, fontWeight: 700, fontSize: 22}} fill={DOWN} opacity={bo}>{u.low}</text>
          </g>
        </svg>
      </>)}
      {panel(1212, 676, <div style={{position: 'absolute', left: 36, right: 36, top: 28}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
          <div style={{...F, fontWeight: 700, fontSize: 28, color: T.ink}}>{d.table.title}</div>
          <div style={{...F, fontWeight: 500, fontSize: 18, color: MUTE}}>{d.table.sub}</div>
        </div>
        <div style={{display: 'flex', marginTop: 18, ...F, fontWeight: 700, fontSize: 20}}>
          <div style={{width: 160}} />{d.table.cols.map((t: string, j: number) => <div key={t} style={{flex: 1, textAlign: 'right', color: j === 2 ? T.accent : T.ink2}}>{t}</div>)}
        </div>
        {d.table.rows.map((r: any) => <div key={r.k} style={{display: 'flex', alignItems: 'center', height: 48, borderTop: `1px solid ${T.line}`, ...F}}>
          <div style={{width: 160, fontWeight: 500, fontSize: 22, color: T.ink2}}>{r.k}</div>
          {r.v.map((t: string, j: number) => <div key={j} style={{flex: 1, textAlign: 'right', fontWeight: 700, fontSize: 22, color: r.x ? (j === 2 ? T.accent : T.rise) : t.startsWith('−') ? DOWN : T.rise}}>{t}</div>)}
        </div>)}
        <div style={{height: 2, background: T.line, marginTop: 18}} />
        {d.facts.map((x: any, i: number) => <div key={x.k} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: 64, opacity: x.at ? show(x.at, 0) : 1, ...F}}>
          <div style={{fontWeight: 500, fontSize: 22, color: MUTE}}>{x.k}</div>
          <div style={{fontWeight: 700, fontSize: 28, color: x.down ? DOWN : T.ink}}>{x.v}</div>
        </div>)}
      </div>)}
      <div style={{position: 'absolute', left: 32, top: 902, width: 1856, ...F, fontWeight: 500, fontSize: fit(d.source, 1856, 22, 16), color: MUTE, whiteSpace: 'nowrap'}}>{d.source}</div>
      <TallyCaption lines={tl(s.lines)} />
    </AbsoluteFill>
  );
};

const PARTS: Record<string, React.FC<{s: CScene}>> = {card: Card, line: Line, eq: Eq, vbars: VBarsBoard, hbars: HBarsBoard, groups: Groups, table: Table,
  three: Three, sentence: Sentence, dots: Dots, rows: Rows, twocol: TwoCol, sonpum: Sonpum};
export const LBoard: React.FC<{s: CScene}> = ({s}) => {
  const P = PARTS[s.data.part];
  if (!P) throw new Error('lev1kit: unknown part ' + s.data.part);
  return <P s={s} />;
};
