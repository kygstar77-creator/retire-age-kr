// BD-1 손품 화면(12/18 견본 → 12/18 본 빌드): 왼쪽 지도(OpenFreeMap) — 단지 경계·역까지 직선·학교, 오른쪽 단지 정보 칸.
// 지도가 단지로 다가가면(0~45프레임) 정보 칸이 열린다(40~64). 그 뒤 말 줄(beats)마다 정보 칸의 해당 칸에 밑색이 옮겨 간다(hi).
// 매물·호가 칸은 없다(공인중개사법 제18조의2③) — 값은 국토부 실거래·공동주택 단지정보·OSM·성남시 고시만.
// 화면 글자는 전부 props(d)에서 온다 — lfrender text가 props 문자열을 screen_text.txt로 모아 편집 검수에 올린다(이 파일은 한글 글자를 만들지 않는다).
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {T, F, FONT_CSS, CL} from '../parts/fm';
import {FrameMap, CreditBar, project, Cam, CREDIT_H} from '../parts/map';
import {camFor, pathOf, hideLabels} from './geo';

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
const PREP = hideLabels(['water_name_point_label']); // 아래 출처 띠가 '분당호'를 가렸다
export const SP_PANEL = {x: 1176, y: 64, w: 716, bottom: 236};   // 아래 236px = 자막(출처 띠 위로 올림, 위 끝 866px) 자리 — 12/18 스틸: 200이면 자막이 칸 아래를 14px 덮음
const ease = Easing.inOut(Easing.cubic);

const Chart: React.FC<{c: NonNullable<SonpumData['chart']>; p: number}> = ({c, p}) => {
  const W = 636, H = 176, L = 64, B = 30;
  const t0 = 2023 * 12, t1 = 2026 * 12 + 12;
  const tx = (ym: string, d = 15) => { const [y, m] = ym.split('-').map(Number); return L + ((y * 12 + m - 1 + d / 31 - t0) / (t1 - t0)) * (W - L); };
  const ty = (v: number) => (H - B) - ((v - c.lo) / (c.hi - c.lo)) * (H - B - 8);
  const show = c.deals.filter((x) => tx(x.ym, x.d) <= L + (W - L) * p);
  return (
    <svg width={W} height={H} style={{display: 'block'}}>
      {c.ticks.map((v) => <g key={v}><line x1={L} x2={W} y1={ty(v)} y2={ty(v)} stroke={T.line} strokeWidth={2} /><text x={L - 10} y={ty(v) + 7} textAnchor="end" style={{...F, fontWeight: 500, fontSize: 20}} fill={T.ink3}>{`${v / 10000}${c.unit}`}</text></g>)}
      {[2023, 2024, 2025, 2026].map((y) => <text key={y} x={tx(`${y}-07`, 1)} y={H - 4} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: 20}} fill={T.ink3}>{y}</text>)}
      {c.vline ? <line x1={tx(c.vline.ym, c.vline.d)} x2={tx(c.vline.ym, c.vline.d)} y1={4} y2={H - B} stroke={T.ink} strokeWidth={2} strokeDasharray="6 6" opacity={0.5} /> : null}
      {show.map((x, i) => <circle key={i} cx={tx(x.ym, x.d)} cy={ty(x.amt)} r={5} fill={T.ink3} opacity={0.75} />)}
      {c.marks.map((m, i) => tx(m.ym, m.d) <= L + (W - L) * p ? <g key={i}>
        <circle cx={tx(m.ym, m.d)} cy={ty(m.amt)} r={10} fill={T.accent} stroke="#fff" strokeWidth={3} />
        <text x={Math.min(tx(m.ym, m.d) - 14, W - 4)} y={i % 2 ? Math.min(H - B - 6, ty(m.amt) + 30) : Math.max(24, ty(m.amt) - 18)} textAnchor="end" style={{...F, fontWeight: 700, fontSize: 22}} fill={T.accent}>{m.label}</text>
      </g> : null)}
    </svg>
  );
};

export const Sonpum: React.FC<{d: SonpumData; beats?: number[]; total?: number}> = ({d, beats = [0], total = 150}) => {
  const f = useCurrentFrame();
  const size = {w: 1920, h: 1080};
  // 단지와 역의 가운데를 지도 칸(왼쪽 1176px, 위 0~880) 가운데에
  const mid = {lng: (d.ll[0] + d.station.ll[0]) / 2, lat: (d.ll[1] + d.station.ll[1]) / 2};
  const end = camFor(mid.lng, mid.lat, 14.6, 590, 430);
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
  const chartP = interpolate(f, [62, 110], [0, 1], CL);
  // 지금 말 줄의 밑색 칸
  let cur = ''; let curAt = 0;
  for (const h of d.hi ?? []) { const a = beats[h.at] ?? 1e9; if (f >= a) { cur = h.key; curAt = a; } }
  const hiO = interpolate(f, [curAt, curAt + 10], [0, 1], CL);
  const box = (key: string): React.CSSProperties => cur === key ? {background: `rgba(255,90,0,${0.12 * hiO})`, boxShadow: `inset 6px 0 0 rgba(255,90,0,${hiO})`, borderRadius: 12} : {borderRadius: 12};
  const sec = (key: string, title: string, sub?: string) => (
    <div style={{display: 'flex', alignItems: 'baseline', gap: 12, marginTop: 18, marginBottom: 8, padding: '4px 12px', ...box(key)}}>
      <div style={{...F, fontWeight: 700, fontSize: 26, color: T.ink}}>{title}</div>
      {sub ? <div style={{...F, fontWeight: 500, fontSize: 20, color: T.ink3}}>{sub}</div> : null}
    </div>
  );
  const maxA = Math.max(1, ...(d.areas?.rows ?? []).map((r) => r.v));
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
        {/* 역 */}
        <div style={{position: 'absolute', left: sx.x - 20, top: sx.y - 20, width: 40, height: 40, borderRadius: 20, background: T.ink, border: '6px solid #fff', boxSizing: 'border-box'}} />
        <div style={{position: 'absolute', left: sx.x + 30, top: sx.y - 30, background: T.ink, color: '#fff', borderRadius: 12, padding: '6px 14px', ...F, fontWeight: 700, fontSize: 28, whiteSpace: 'nowrap'}}>{d.station.name} <span style={{fontWeight: 500, fontSize: 22, color: '#c9ccd3'}}>{d.station.line}</span></div>
        <div style={{position: 'absolute', left: c.x + (sx.x - c.x) * 0.7 + 18, top: c.y + (sx.y - c.y) * 0.7 - 22, background: '#fff', borderRadius: 10, padding: '4px 12px', ...F, fontWeight: 700, fontSize: 26, color: T.ink, whiteSpace: 'nowrap'}}>{d.station.distText}</div>
        {/* 학교 */}
        {(d.schools ?? []).map((s) => { const q = proj(s); return (
          <div key={s.name} style={{position: 'absolute', left: q.x - 10, top: q.y - 10, display: 'flex', alignItems: 'center', gap: 6}}>
            <div style={{width: 20, height: 20, borderRadius: 4, background: '#fff', border: `4px solid ${T.ink2}`, boxSizing: 'border-box'}} />
            <div style={{...F, fontWeight: 700, fontSize: 22, color: T.ink2, background: 'rgba(255,255,255,0.85)', borderRadius: 6, padding: '0 6px'}}>{s.name}</div>
          </div>); })}
        {/* 이웃 단지 이름(점선 경계) */}
        {(d.extra ?? []).map((x, i) => { const q = P(x.ll); return (
          <div key={x.name} style={{position: 'absolute', left: q.x, top: q.y, transform: 'translate(-50%, -50%)', background: cur === `x${i}` ? T.accent : 'rgba(255,255,255,0.92)', color: cur === `x${i}` ? '#fff' : T.ink2, borderRadius: 10, padding: '4px 12px', ...F, fontWeight: 700, fontSize: 24, whiteSpace: 'nowrap'}}>{x.name}</div>); })}
        {/* 말풍선(오른 폭) */}
        {(d.bubbles ?? []).map((n) => { const q = P(n.ll); const main = !!n.main; return (
          <div key={n.name} style={{position: 'absolute', left: q.x, top: Math.min(q.y, 800), transform: 'translate(-50%, -100%)', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
            <div style={{background: main ? T.accent : '#fff', color: main ? '#fff' : T.ink, borderRadius: 14, padding: main ? '8px 18px' : '6px 14px', textAlign: 'center', boxShadow: '0 6px 18px rgba(0,0,0,0.2)', whiteSpace: 'nowrap'}}>
              <div style={{...F, fontWeight: 700, fontSize: main ? 24 : 20, opacity: 0.9}}>{n.name}</div>
              <div style={{...F, fontWeight: 700, fontSize: main ? 40 : 30, lineHeight: 1.05}}>{n.text}</div>
            </div>
            <div style={{width: 0, height: 0, borderLeft: '10px solid transparent', borderRight: '10px solid transparent', borderTop: `12px solid ${main ? T.accent : '#fff'}`}} />
          </div>); })}
      </div>
      {/* 정보 칸 */}
      <div style={{position: 'absolute', left: SP_PANEL.x, top: SP_PANEL.y, width: SP_PANEL.w, bottom: SP_PANEL.bottom, background: T.surface, borderRadius: 28, padding: '28px 36px', boxSizing: 'border-box',
        opacity: op, transform: `translateX(${(1 - op) * 80}px)`, overflow: 'hidden'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <div style={{...F, fontWeight: 700, fontSize: 22, color: T.accent, background: T.soft, borderRadius: 8, padding: '3px 12px', whiteSpace: 'nowrap'}}>{d.tag}</div>
          <div style={{...F, fontWeight: 500, fontSize: 22, color: T.ink3, whiteSpace: 'nowrap'}}>{d.addr}</div>
        </div>
        <div style={{...F, fontWeight: 700, fontSize: 50, color: T.ink, marginTop: 4, whiteSpace: 'nowrap'}}>{d.name}</div>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', rowGap: 8, columnGap: 12, marginTop: 10}}>
          {d.facts.map((x, i) => <div key={x.k} style={{padding: '4px 12px', ...box(`f${i}`)}}><div style={{...F, fontWeight: 500, fontSize: 20, color: T.ink3}}>{x.k}</div><div style={{...F, fontWeight: 700, fontSize: 30, color: T.ink, whiteSpace: 'nowrap'}}>{x.v}</div></div>)}
        </div>
        {d.chart ? <>{sec('chart', d.chart.title, d.chart.sub)}<Chart c={d.chart} p={chartP} /></> : null}
        {d.areas ? <>{sec('areas', d.areas.title, d.areas.sub)}
          {d.areas.rows.map((r) => (
            <div key={r.k} style={{display: 'flex', alignItems: 'center', gap: 14, height: 40, padding: '0 12px'}}>
              <div style={{width: 130, ...F, fontWeight: 700, fontSize: 24, color: T.ink, whiteSpace: 'nowrap'}}>{r.k}</div>
              <div style={{flex: 1, height: 18, background: T.bg, borderRadius: 9}}><div style={{width: `${(r.v / maxA) * 100 * interpolate(f, [62, 100], [0, 1], CL)}%`, height: 18, borderRadius: 9, background: T.accent}} /></div>
              <div style={{width: 90, textAlign: 'right', ...F, fontWeight: 700, fontSize: 24, color: T.ink2, whiteSpace: 'nowrap'}}>{r.n}</div>
            </div>))}</> : null}
        {d.recent ? <>{sec('recent', d.recent.title)}
          {d.recent.rows.map((r) => (
            <div key={r.date + r.fl} style={{display: 'flex', ...F, fontSize: 24, lineHeight: '36px', color: T.ink2, padding: '0 12px'}}>
              <div style={{width: 170, fontWeight: 500}}>{r.date}</div>
              <div style={{minWidth: 110, paddingRight: 24, fontWeight: 500, whiteSpace: 'nowrap'}}>{r.fl}</div>
              <div style={{fontWeight: 700, color: T.ink, whiteSpace: 'nowrap'}}>{r.amt}</div>
            </div>))}</> : null}
      </div>
      <CreditBar note={d.source} />
    </AbsoluteFill>
  );
};
export const SONPUM_CAP_LIFT = CREDIT_H;   // 이 화면의 자막은 출처 띠 위로
