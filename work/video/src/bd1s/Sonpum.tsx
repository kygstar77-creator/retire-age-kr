// BD-1 손품 화면(12/18 견본 → 12/18 본 빌드): 왼쪽 지도(OpenFreeMap) — 단지 경계·역까지 직선·학교, 오른쪽 단지 정보 칸.
// 지도가 단지로 다가가면(0~45프레임) 정보 칸이 열린다(40~64). 그 뒤 말 줄(beats)마다 정보 칸의 해당 칸에 밑색이 옮겨 간다(hi).
// 매물·호가 칸은 없다(공인중개사법 제18조의2③) — 값은 국토부 실거래·공동주택 단지정보·OSM·성남시 고시만.
// 12/19 최소 글자 54px(registry B-61, 코디 '정보를 빼지 말고 칸을 줄이거나 화면을 나눈다'): 모든 글자 54px↑(출처 띠만 예외).
//   정보 칸을 넓히고(716→840px) 한 번에 다 보이던 칸을 세 쪽으로 나눴다 — A 단지 정보(이름·사실 넷) · B 실거래 그래프 · C 면적별 거래·최근 거래.
//   쪽은 말 줄 박자(hi)를 따라 넘어간다(f*→A, chart→B, areas·recent→C). hi에 없는 쪽은 마지막 쪽 시간을 나눠 그 앞에 보인다.
//   지도 타일 글자(24~28px)는 끄고(hideAllText), 지도 위 우리 라벨(역·거리·학교·이웃 단지·말풍선)도 54px↑로.
// 화면 글자는 전부 props(d)에서 온다 — lfrender text가 props 문자열을 screen_text.txt로 모아 편집 검수에 올린다(이 파일은 한글 글자를 만들지 않는다).
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {T, F, FONT_CSS, CL} from '../parts/fm';
import {FrameMap, CreditBar, project, Cam, CREDIT_H, textW} from '../parts/map';
import {camFor, pathOf, hideAllText} from './geo';

type LL = [number, number];
type Pt = {ym: string; d: number; amt: number};
export type SonpumData = {
  name: string; addr: string; tag: string; ll: LL; poly: number[][][];
  extra?: {name: string; poly: number[][][]; ll: LL}[];
  facts: {k: string; v: string}[];
  station: {name: string; line: string; ll: LL; distText: string};
  schools?: {name: string; lng: number; lat: number}[];
  bubbles?: {name: string; text: string; ll: LL; main?: boolean}[];
  chart?: {title: string; sub?: string; unit: string; lo: number; hi: number; ticks: number[]; vline?: {ym: string; d: number}; deals: Pt[]; marks: (Pt & {label: string})[]};
  areas?: {title: string; sub?: string; rows: {k: string; n: string; v: number}[]};
  recent?: {title: string; rows: {date: string; fl: string; amt: string}[]};
  hi?: {at: number; key: string}[];
  source: string;
};
const PREP = hideAllText;
export const SP_PANEL = {x: 1052, y: 96, w: 840, bottom: 236};   // 아래 236px = 자막(출처 띠 위로 올림, 위 끝 866px) 자리 · 위 96 = 장 띠(54px) 아래
const PAD = 36, IW = SP_PANEL.w - PAD * 2;   // 칸 안 폭 768
const MAPW = SP_PANEL.x - 24;               // 지도 라벨이 들어갈 왼쪽 폭
const ease = Easing.inOut(Easing.cubic);
const S = 54;                                // 최소 글자(B-61)

const Chart: React.FC<{c: NonNullable<SonpumData['chart']>; p: number; H: number}> = ({c, p, H}) => {
  const W = IW;
  const tick = (v: number) => `${v / 10000}${c.unit}`;
  const L = 16 + Math.max(...c.ticks.map((v) => textW(tick(v), 500, S))), B = 70;
  const t0 = 2023 * 12, t1 = 2026 * 12 + 12;
  const tx = (ym: string, d = 15) => { const [y, m] = ym.split('-').map(Number); return L + ((y * 12 + m - 1 + d / 31 - t0) / (t1 - t0)) * (W - L); };
  const ty = (v: number) => (H - B) - ((v - c.lo) / (c.hi - c.lo)) * (H - B - 16);
  const show = c.deals.filter((x) => tx(x.ym, x.d) <= L + (W - L) * p);
  return (
    <svg width={W} height={H} style={{display: 'block', overflow: 'visible'}}>
      {c.ticks.map((v) => <g key={v}><line x1={L} x2={W} y1={ty(v)} y2={ty(v)} stroke={T.line} strokeWidth={2} /><text x={L - 12} y={ty(v) + 19} textAnchor="end" style={{...F, fontWeight: 500, fontSize: S}} fill={T.ink3}>{tick(v)}</text></g>)}
      {[2023, 2024, 2025, 2026].map((y) => <text key={y} x={tx(`${y}-07`, 1)} y={H - 8} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: S}} fill={T.ink3}>{y}</text>)}
      {c.vline ? <line x1={tx(c.vline.ym, c.vline.d)} x2={tx(c.vline.ym, c.vline.d)} y1={4} y2={H - B} stroke={T.ink} strokeWidth={3} strokeDasharray="8 8" opacity={0.5} /> : null}
      {show.map((x, i) => <circle key={i} cx={tx(x.ym, x.d)} cy={ty(x.amt)} r={7} fill={T.ink3} opacity={0.75} />)}
      {c.marks.map((m, i) => { if (tx(m.ym, m.d) > L + (W - L) * p) return null;
        const x = tx(m.ym, m.d), y = ty(m.amt), w = textW(m.label, 700, S);
        const left = x - 18 - w >= L;   // 점 왼쪽(눈금 글자 오른쪽)에 들어가면 왼쪽, 아니면 오른쪽
        const ly = i % 2 ? Math.min(H - B - 10, y + 66) : Math.max(48, y - 22);
        return <g key={i}>
          <circle cx={x} cy={y} r={12} fill={T.accent} stroke="#fff" strokeWidth={3} />
          <text x={left ? x - 18 : Math.min(x + 18, W - w)} y={ly} textAnchor={left ? 'end' : 'start'} style={{...F, fontWeight: 700, fontSize: S}} fill={T.accent}>{m.label}</text>
        </g>; })}
    </svg>
  );
};

type PK = 'A' | 'B' | 'C';
const pageOf = (key: string): PK | null => key.startsWith('f') ? 'A' : key === 'chart' ? 'B' : key === 'areas' || key === 'recent' ? 'C' : null;

export const Sonpum: React.FC<{d: SonpumData; beats?: number[]; total?: number}> = ({d, beats = [0], total = 150}) => {
  const f = useCurrentFrame();
  const size = {w: 1920, h: 1080};
  // 단지와 역의 가운데를 지도 칸(왼쪽 1052px, 위 0~880) 가운데에
  const mid = {lng: (d.ll[0] + d.station.ll[0]) / 2, lat: (d.ll[1] + d.station.ll[1]) / 2};
  const end = camFor(mid.lng, mid.lat, 14.6, MAPW / 2, 450);
  const start: Cam = camFor(mid.lng, mid.lat, 13.2, 960, 520);
  const t = ease(interpolate(f, [0, 45], [0, 1], CL));
  const s0 = Math.pow(2, -start.zoom), s1 = Math.pow(2, -end.zoom), zoom0 = start.zoom + (end.zoom - start.zoom) * t, w = (Math.pow(2, -zoom0) - s0) / (s1 - s0);
  const drift = interpolate(f, [45, Math.max(46, total)], [0, 0.22], CL);   // 다가간 뒤 천천히 더 다가감(같은 화면이 길게 멈추지 않게)
  const cam: Cam = {lng: start.lng + (end.lng - start.lng) * w, lat: start.lat + (end.lat - start.lat) * w, zoom: zoom0 + drift};
  const proj = (p: {lng: number; lat: number}) => project(cam, p, size);
  const P = (ll: LL) => proj({lng: ll[0], lat: ll[1]});
  const op = interpolate(f, [40, 64], [0, 1], {...CL, easing: Easing.out(Easing.cubic)});
  const lay = interpolate(f, [30, 50], [0, 1], CL);
  const c = P(d.ll), sx = P(d.station.ll);
  // 지금 말 줄의 밑색 칸
  let cur = ''; let curAt = 0;
  for (const h of d.hi ?? []) { const a = beats[h.at] ?? 1e9; if (f >= a) { cur = h.key; curAt = a; } }
  const hiO = interpolate(f, [curAt, curAt + 10], [0, 1], CL);
  // 쪽 나누기: hi 순서대로 쪽을 넘기고, hi에 없는 쪽은 마지막 쪽 시간을 나눠 그 앞에
  const have: PK[] = ['A', ...(d.chart ? ['B' as PK] : []), ...(d.areas || d.recent ? ['C' as PK] : [])];
  let seg: {p: PK; a: number}[] = [{p: 'A', a: 0}];
  for (const h of d.hi ?? []) { const pk = pageOf(h.key); if (!pk || !have.includes(pk)) continue; if (seg[seg.length - 1].p !== pk) seg.push({p: pk, a: beats[h.at] ?? 1e9}); }
  const miss = have.filter((pk) => !seg.some((x) => x.p === pk));
  if (miss.length && seg.length === 1) {   // hi로 넘기는 쪽이 없으면: 칸이 열린 뒤(64) 남은 시간을 쪽 수로 나눔
    const span = (total - 64) / (1 + miss.length); miss.forEach((pk, i) => seg.push({p: pk, a: Math.round(64 + span * (i + 1))}));
  } else if (miss.length) {                // 마지막 쪽 시간을 나눠 빠진 쪽을 그 앞에
    const last = seg.pop()!; const span = (total - last.a) / (miss.length + 1);
    miss.forEach((pk, i) => seg.push({p: pk, a: Math.round(last.a + span * i)})); seg.push({p: last.p, a: Math.round(last.a + span * miss.length)});
  }
  const winO = (i: number) => { const a = seg[i].a, b = seg[i + 1]?.a ?? 1e9; return (i === 0 ? 1 : interpolate(f, [a, a + 10], [0, 1], CL)) * (1 - interpolate(f, [b, b + 10], [0, 1], CL)); };
  const pageO = (pk: PK) => Math.max(0, ...seg.map((x, i) => x.p === pk ? winO(i) : 0));
  const firstAt = (pk: PK) => seg.find((x) => x.p === pk)?.a ?? 1e9;
  const chartP = interpolate(f, [firstAt('B') + 6, firstAt('B') + 54], [0, 1], CL);
  const areaP = interpolate(f, [firstAt('C') + 6, firstAt('C') + 44], [0, 1], CL);
  const box = (key: string): React.CSSProperties => cur === key ? {background: `rgba(255,90,0,${0.12 * hiO})`, boxShadow: `inset 8px 0 0 rgba(255,90,0,${hiO})`} : {};
  const sec = (key: string, title: string, sub?: string, first = false) => (
    <div style={{marginTop: first ? 0 : 24, marginBottom: 10, padding: '2px 14px', ...box(key)}}>
      <div style={{...F, fontWeight: 700, fontSize: S, lineHeight: 1.25, color: T.ink, wordBreak: 'keep-all'}}>{title}</div>
      {sub ? <div style={{...F, fontWeight: 500, fontSize: S, lineHeight: 1.25, color: T.ink3, wordBreak: 'keep-all'}}>{sub}</div> : null}
    </div>
  );
  const maxA = Math.max(1, ...(d.areas?.rows ?? []).map((r) => r.v));
  const nameFs = Math.max(S, Math.min(72, Math.floor(IW / Math.max(1, textW(d.name, 700, 100) / 100))));
  const areaK = Math.max(0, ...(d.areas?.rows ?? []).map((r) => textW(r.k, 700, S))) * 1.08 + 12;
  const areaN = Math.max(0, ...(d.areas?.rows ?? []).map((r) => textW(r.n, 700, S))) * 1.08 + 12;
  const subLines = (t?: string) => !t ? 0 : Math.ceil(textW(t, 500, S) / (IW - 28));
  const chartH = d.chart ? Math.min(460, 692 - 24 - Math.round(S * 1.25) * (1 + subLines(d.chart.sub)) - 10) : 0;
  // 지도 라벨: 왼쪽 지도 칸(0~MAPW) 안으로 밀어 넣는다
  const inMap = (x: number, w: number) => Math.max(16, Math.min(MAPW - 16 - w, x));
  const stW = Math.max(textW(d.station.name, 700, S), textW(d.station.line, 500, S)) + 32;
  const stRight = sx.x + 34 + stW <= MAPW - 16;
  // 지도 라벨 자리: 54px로 커져 서로 겹친다 → 말풍선·역 상자를 먼저 놓고, 거리·학교·이웃 단지 이름은 후보 자리 중 안 겹치는 첫 곳
  type Bx = {x: number; y: number; w: number; h: number};
  const LH = Math.round(S * 1.2) + 4;
  const placed: Bx[] = [];
  const ov = (a: Bx, b: Bx) => Math.max(0, Math.min(a.x + a.w, b.x + b.w) + 8 - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.h, b.y + b.h) + 6 - Math.max(a.y, b.y));
  const cost = (a: Bx) => placed.reduce((t, b) => t + ov(a, b), 0) + (a.y < 90 || a.y + a.h > 860 ? 1e5 : 0);   // 위 장 띠·아래 자막 자리도 피함
  // 안 겹치는 첫 후보, 다 겹치면 겹친 넓이가 가장 작은 후보
  const pick = (cands: Bx[]) => { let best = cands[0], bc = Infinity; for (const x of cands) { const k = cost(x); if (k === 0) { best = x; break; } if (k < bc) { bc = k; best = x; } } placed.push(best); return best; };
  placed.push({x: stRight ? sx.x + 34 : sx.x - 34 - stW, y: sx.y - 40, w: stW, h: LH * 2 + 4}, {x: sx.x - 20, y: sx.y - 20, w: 40, h: 40});
  const schools = (d.schools ?? []).map((s) => ({s, q: proj(s)}));
  schools.forEach(({q}) => placed.push({x: q.x - 12, y: q.y - 12, w: 24, h: 24}));
  // 말풍선: 54px로 넓어져 학교·역을 덮는다 → 덮으면 위로 들어 올리고(lift) 단지 자리까지 선을 긋는다
  const bubPos = (d.bubbles ?? []).map((n) => { const q = P(n.ll); const main = !!n.main; const vf = main ? 80 : 64;
    const bw = Math.max(textW(n.name, 700, S), textW(n.text, 700, vf)) + (main ? 44 : 36); const top0 = Math.min(q.y, 800); const bx = inMap(q.x - bw / 2, bw);
    const bh = (main ? 16 : 12) + Math.round(S * 1.2) + Math.round(vf * 1.05);
    const soft = schools.map(({s, q: sq}) => ({x: sq.x - 20, y: sq.y - LH / 2, w: textW(s.name, 700, S) + 56, h: LH}));   // 학교 이름이 들어갈 자리도 비워 두면 좋다
    let lift = 0, bc = Infinity;
    for (const L of [0, 80, 160, 240, 320]) { const b0 = {x: bx, y: top0 - 12 - bh - L, w: bw, h: bh + 14}; const k = cost(b0) * 4 + soft.reduce((t, o) => t + ov(b0, o), 0) + L * 20; if (k < bc) { bc = k; lift = L; } }
    const top = top0 - lift; placed.push({x: bx, y: top - 12 - bh, w: bw, h: bh + 14});
    return {n, q, main, vf, bw, bx, top, top0}; });
  // 학교 이름(점 자리가 정해진 것)을 먼저, 거리 글은 선을 따라 후보가 많으니 그다음
  const schoolPos = schools.map(({s, q}) => { const w = textW(s.name, 700, S) + 16;
    return {s, q, b: pick([{x: q.x + 20, y: q.y - LH / 2, w, h: LH}, {x: q.x - 20 - w, y: q.y - LH / 2, w, h: LH}, {x: q.x - w / 2, y: q.y - 18 - LH, w, h: LH}, {x: q.x - w / 2, y: q.y + 18, w, h: LH}].map((b) => ({...b, x: inMap(b.x, b.w)})))}; });
  const dw = textW(d.station.distText, 700, S) + 28;
  const dist = pick([0.55, 0.35, 0.75, 0.2, 0.9].flatMap((t) => { const x = c.x + (sx.x - c.x) * t, y0 = c.y + (sx.y - c.y) * t - LH / 2;
    return [0, LH + 10, -LH - 10].flatMap((dy) => [{x: inMap(x + 22, dw), y: y0 + dy, w: dw, h: LH}, {x: inMap(x - 22 - dw, dw), y: y0 + dy, w: dw, h: LH}]); }));
  const extraPos = (d.extra ?? []).map((x, i) => { const q = P(x.ll); const w = textW(x.name, 700, S) + 28;
    return {x, i, b: pick([0, -LH - 10, LH + 10, -2 * LH - 20, 2 * LH + 20].map((dy) => ({x: inMap(q.x - w / 2, w), y: q.y - LH / 2 + dy, w, h: LH})))}; });
  const page = (pk: PK, ch: React.ReactNode) => <div style={{position: 'absolute', left: PAD, right: PAD, top: 28, opacity: pageO(pk)}}>{ch}</div>;
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <FrameMap cam={cam} startCam={start} prepare={PREP} />
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: lay}}>
        {(d.extra ?? []).map((x, i) => <path key={i} d={pathOf(x.poly, proj)} fill={cur === `x${i}` ? T.accent : '#8a909a'} fillOpacity={cur === `x${i}` ? 0.3 * hiO : 0.18} stroke={cur === `x${i}` ? T.accent : '#6b717b'} strokeWidth={4} strokeDasharray={cur === `x${i}` ? undefined : '10 8'} strokeLinejoin="round" />)}
        <path d={pathOf(d.poly, proj)} fill={T.accent} fillOpacity={0.3} stroke={T.accent} strokeWidth={5} strokeLinejoin="round" />
        <line x1={c.x} y1={c.y} x2={sx.x} y2={sx.y} stroke={T.ink} strokeWidth={5} strokeDasharray="16 12" strokeLinecap="round" opacity={0.8} />
      </svg>
      <div style={{opacity: lay}}>
        {/* 역 — 이름 한 줄, 노선 한 줄(54px 둘을 한 줄에 두면 700px 넘는 역이 있다) */}
        <div style={{position: 'absolute', left: sx.x - 20, top: sx.y - 20, width: 40, height: 40, borderRadius: 20, background: T.ink, border: '6px solid #fff', boxSizing: 'border-box'}} />
        <div style={{position: 'absolute', left: stRight ? sx.x + 34 : sx.x - 34 - stW, top: sx.y - 40, width: stW, boxSizing: 'border-box', background: T.ink, color: '#fff', borderRadius: 12, padding: '4px 16px', ...F, whiteSpace: 'nowrap', textAlign: stRight ? 'left' : 'right'}}>
          <div style={{fontWeight: 700, fontSize: S, lineHeight: 1.2}}>{d.station.name}</div>
          <div style={{fontWeight: 500, fontSize: S, lineHeight: 1.2, color: '#c9ccd3'}}>{d.station.line}</div>
        </div>
        <div style={{position: 'absolute', left: dist.x, top: dist.y, background: '#fff', borderRadius: 10, padding: '2px 14px', ...F, fontWeight: 700, fontSize: S, lineHeight: 1.2, color: T.ink, whiteSpace: 'nowrap', boxShadow: '0 4px 12px rgba(0,0,0,0.15)'}}>{d.station.distText}</div>
        {/* 학교 — 네모 표시는 학교 자리에, 이름은 겹치지 않는 쪽에 */}
        {schoolPos.map(({s, q, b}) => (
          <React.Fragment key={s.name}>
            <div style={{position: 'absolute', left: q.x - 12, top: q.y - 12, width: 24, height: 24, borderRadius: 4, background: '#fff', border: `5px solid ${T.ink2}`, boxSizing: 'border-box'}} />
            <div style={{position: 'absolute', left: b.x, top: b.y, ...F, fontWeight: 700, fontSize: S, lineHeight: 1.2, color: T.ink2, background: 'rgba(255,255,255,0.88)', borderRadius: 6, padding: '0 8px', whiteSpace: 'nowrap'}}>{s.name}</div>
          </React.Fragment>))}
        {/* 이웃 단지 이름(점선 경계) */}
        {extraPos.map(({x, i, b}) => (
          <div key={x.name} style={{position: 'absolute', left: b.x, top: b.y, background: cur === `x${i}` ? T.accent : 'rgba(255,255,255,0.92)', color: cur === `x${i}` ? '#fff' : T.ink2, borderRadius: 10, padding: '2px 14px', ...F, fontWeight: 700, fontSize: S, lineHeight: 1.2, whiteSpace: 'nowrap'}}>{x.name}</div>))}
        {/* 말풍선(오른 폭) — 풍선은 지도 칸 안으로 밀고, 꼬리는 단지 자리에 */}
        {bubPos.map(({n, q, main, vf, bw, bx, top, top0}) => <React.Fragment key={n.name}>
            {top < top0 ? <svg style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, overflow: 'visible'}}><line x1={q.x} x2={q.x} y1={top - 2} y2={top0} stroke={main ? T.accent : T.ink2} strokeWidth={5} /><circle cx={q.x} cy={top0} r={9} fill={main ? T.accent : T.ink2} stroke="#fff" strokeWidth={3} /></svg> : null}
            <div style={{position: 'absolute', left: bx, top, width: bw, boxSizing: 'border-box', transform: 'translateY(calc(-100% - 12px))', background: main ? T.accent : '#fff', color: main ? '#fff' : T.ink, borderRadius: 14, padding: main ? '8px 22px' : '6px 18px', textAlign: 'center', boxShadow: '0 6px 18px rgba(0,0,0,0.2)', whiteSpace: 'nowrap'}}>
              <div style={{...F, fontWeight: 700, fontSize: S, lineHeight: 1.2, opacity: 0.92}}>{n.name}</div>
              <div style={{...F, fontWeight: 700, fontSize: vf, lineHeight: 1.05}}>{n.text}</div>
            </div>
            <div style={{position: 'absolute', left: q.x - 12, top: top - 13, width: 0, height: 0, borderLeft: '12px solid transparent', borderRight: '12px solid transparent', borderTop: `14px solid ${main ? T.accent : '#fff'}`}} />
          </React.Fragment>)}
      </div>
      {/* 정보 칸 — 세 쪽 */}
      <div style={{position: 'absolute', left: SP_PANEL.x, top: SP_PANEL.y, width: SP_PANEL.w, bottom: SP_PANEL.bottom, background: T.surface, borderRadius: 8, boxSizing: 'border-box',
        opacity: op, transform: `translateX(${(1 - op) * 80}px)`, overflow: 'hidden'}}>
        {page('A', <>
          <div style={{display: 'flex', flexWrap: 'wrap', alignItems: 'baseline', columnGap: 18, rowGap: 2}}>
            <div style={{...F, fontWeight: 700, fontSize: S, lineHeight: 1.25, color: T.accent, background: T.soft, padding: '0 14px', whiteSpace: 'nowrap'}}>{d.tag}</div>
            <div style={{...F, fontWeight: 500, fontSize: S, lineHeight: 1.25, color: T.ink3, wordBreak: 'keep-all'}}>{d.addr}</div>
          </div>
          <div style={{...F, fontWeight: 700, fontSize: nameFs, lineHeight: 1.15, color: T.ink, marginTop: 10, whiteSpace: 'nowrap'}}>{d.name}</div>
          <div style={{marginTop: 14}}>
            {d.facts.map((x, i) => <div key={x.k} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 20, padding: '4px 14px', borderTop: i ? `2px solid ${T.line}` : undefined, ...box(`f${i}`)}}>
              <div style={{...F, fontWeight: 500, fontSize: S, lineHeight: 1.25, color: T.ink3, whiteSpace: 'nowrap'}}>{x.k}</div>
              <div style={{...F, fontWeight: 700, fontSize: 58, lineHeight: 1.25, color: T.ink, whiteSpace: 'nowrap'}}>{x.v}</div>
            </div>)}
          </div>
        </>)}
        {d.chart ? page('B', <>{sec('chart', d.chart.title, d.chart.sub, true)}<Chart c={d.chart} p={chartP} H={chartH} /></>) : null}
        {d.areas || d.recent ? page('C', <>
          {d.areas ? <>{sec('areas', d.areas.title, d.areas.sub, true)}
            {d.areas.rows.map((r) => (
              <div key={r.k} style={{display: 'flex', alignItems: 'center', gap: 16, height: 70, padding: '0 14px'}}>
                <div style={{width: areaK, flexShrink: 0, ...F, fontWeight: 700, fontSize: S, color: T.ink, whiteSpace: 'nowrap'}}>{r.k}</div>
                <div style={{flex: 1, height: 24, background: T.bg}}><div style={{width: `${(r.v / maxA) * 100 * areaP}%`, height: 24, background: T.accent}} /></div>
                <div style={{width: areaN, flexShrink: 0, textAlign: 'right', ...F, fontWeight: 700, fontSize: S, color: T.ink2, whiteSpace: 'nowrap'}}>{r.n}</div>
              </div>))}</> : null}
          {d.recent ? <>{sec('recent', d.recent.title, undefined, !d.areas)}
            {d.recent.rows.map((r) => (
              <div key={r.date + r.fl} style={{display: 'flex', flexWrap: 'wrap', alignItems: 'baseline', columnGap: 22, ...F, fontSize: S, lineHeight: 1.25, color: T.ink2, padding: '2px 14px'}}>
                <div style={{fontWeight: 500, whiteSpace: 'nowrap'}}>{r.date}</div>
                <div style={{fontWeight: 500, whiteSpace: 'nowrap'}}>{r.fl}</div>
                <div style={{fontWeight: 700, fontSize: 58, color: T.ink, whiteSpace: 'nowrap', marginLeft: 'auto'}}>{r.amt}</div>
              </div>))}</> : null}
        </>) : null}
      </div>
      <CreditBar note={d.source} />
    </AbsoluteFill>
  );
};
export const SONPUM_CAP_LIFT = CREDIT_H;   // 이 화면의 자막은 출처 띠 위로
