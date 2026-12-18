// BD-1 견본 손품 화면(12/18): 왼쪽 지도(OpenFreeMap) — 단지 경계·오른 폭 말풍선·역 직선거리·학교, 오른쪽 단지 정보 칸.
// 지도가 단지로 다가가면(0~45프레임) 정보 칸이 열린다(40~64). 매물·호가 칸은 없다(공인중개사법 제18조의2③) — 값은 국토부 실거래·공동주택 단지정보·OSM·성남시 고시만.
// 생김새는 파이어맵 토큰(바탕·카드·잉크·주황). 다른 서비스의 로고·색·배치를 옮기지 않는다.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {T, F, FONT_CSS, CL} from '../parts/fm';
import {FrameMap, CreditBar, project, Cam, CREDIT_H} from '../parts/map';
import {camFor, pathOf} from './geo';

type LL = [number, number];
type Deal = {ym: string; d: number; amt: number; fl: number; ar: number};
export type SonpumData = {name: string; addr: string; tag: string; ll: LL; poly: number[][][];
  facts: {k: string; v: string}[]; station: {name: string; line: string; ll: LL; dist: number};
  schools: {name: string; lng: number; lat: number}[]; park: {name: string; ll: LL};
  deals: Deal[]; mark: {ym: string; d: number; amt: number}[]; recent: Deal[];
  neigh: {name: string; pct: number; tag: string; ll: LL}[]; steps: {date: string; what: string; by: string}[]; source: string; bubble?: LL};
export const SONPUM_FRAMES = 150;
const PANEL = {x: 1176, y: 28, w: 716};
const ease = Easing.inOut(Easing.cubic);
const eokS = (m: number) => { const e = Math.floor(m / 10000), r = m % 10000; return r ? `${e}억 ${r.toLocaleString()}만` : `${e}억`; };

const Chart: React.FC<{deals: Deal[]; mark: SonpumData['mark']; p: number}> = ({deals, mark, p}) => {
  const W = 636, H = 176, L = 64, B = 30;
  const t0 = 2023 * 12, t1 = 2026 * 12 + 12;
  const tx = (ym: string, d = 15) => { const [y, m] = ym.split('-').map(Number); return L + ((y * 12 + m - 1 + d / 31 - t0) / (t1 - t0)) * (W - L); };
  const lo = 120000, hi = 240000; const ty = (v: number) => (H - B) - ((v - lo) / (hi - lo)) * (H - B - 8);
  const show = deals.filter((x) => tx(x.ym, x.d) <= L + (W - L) * p);
  return (
    <svg width={W} height={H} style={{display: 'block'}}>
      {[140000, 180000, 220000].map((v) => <g key={v}><line x1={L} x2={W} y1={ty(v)} y2={ty(v)} stroke={T.line} strokeWidth={2} /><text x={L - 10} y={ty(v) + 7} textAnchor="end" style={{...F, fontWeight: 500, fontSize: 20}} fill={T.ink3}>{v / 10000}억</text></g>)}
      {[2023, 2024, 2025, 2026].map((y) => <text key={y} x={tx(`${y}-07`, 1)} y={H - 4} textAnchor="middle" style={{...F, fontWeight: 500, fontSize: 20}} fill={T.ink3}>{y}</text>)}
      <line x1={tx('2024-11', 27)} x2={tx('2024-11', 27)} y1={4} y2={H - B} stroke={T.ink} strokeWidth={2} strokeDasharray="6 6" opacity={0.5} />
      {show.map((x, i) => <circle key={i} cx={tx(x.ym, x.d)} cy={ty(x.amt)} r={5} fill={T.ink3} opacity={0.75} />)}
      {mark.map((m, i) => { const on = tx(m.ym, m.d) <= L + (W - L) * p; return on ? <g key={i}>
        <circle cx={tx(m.ym, m.d)} cy={ty(m.amt)} r={10} fill={T.accent} stroke="#fff" strokeWidth={3} />
        <text x={tx(m.ym, m.d) + (i ? -14 : 14)} y={ty(m.amt) + (i ? -16 : 34)} textAnchor={i ? 'end' : 'start'} style={{...F, fontWeight: 700, fontSize: 22}} fill={T.accent}>{`${m.ym.slice(2, 4)}.${m.ym.slice(5)} ${(m.amt / 10000).toFixed(1)}억`}</text>
      </g> : null; })}
    </svg>
  );
};

export const Sonpum: React.FC<{d: SonpumData}> = ({d}) => {
  const f = useCurrentFrame();
  const size = {w: 1920, h: 1080};
  // 단지와 역의 가운데를 지도 칸(왼쪽 1176px) 가운데에
  const mid = {lng: (d.ll[0] + d.station.ll[0]) / 2, lat: (d.ll[1] + d.station.ll[1]) / 2};
  const end = camFor(mid.lng, mid.lat, 14.6, 590, 430);
  const start: Cam = {...camFor(mid.lng, mid.lat, 13.2, 960, 520)};
  const t = ease(interpolate(f, [0, 45], [0, 1], CL));
  const s0 = Math.pow(2, -start.zoom), s1 = Math.pow(2, -end.zoom), zoom = start.zoom + (end.zoom - start.zoom) * t, w = (Math.pow(2, -zoom) - s0) / (s1 - s0);
  const cam: Cam = {lng: start.lng + (end.lng - start.lng) * w, lat: start.lat + (end.lat - start.lat) * w, zoom};
  const proj = (p: {lng: number; lat: number}) => project(cam, p, size);
  const P = (ll: LL) => proj({lng: ll[0], lat: ll[1]});
  const op = interpolate(f, [40, 64], [0, 1], {...CL, easing: Easing.out(Easing.cubic)});
  const lay = interpolate(f, [30, 50], [0, 1], CL);
  const c = P(d.ll), sx = P(d.station.ll);
  const chartP = interpolate(f, [62, 110], [0, 1], CL);
  const maxPct = Math.max(...d.neigh.map((n) => n.pct));
  const sec = (title: string, sub?: string) => (
    <div style={{display: 'flex', alignItems: 'baseline', gap: 12, marginTop: 22, marginBottom: 10}}>
      <div style={{...F, fontWeight: 700, fontSize: 26, color: T.ink}}>{title}</div>
      {sub ? <div style={{...F, fontWeight: 500, fontSize: 20, color: T.ink3}}>{sub}</div> : null}
    </div>
  );
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <FrameMap cam={cam} startCam={start} />
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: lay}}>
        <path d={pathOf(d.poly, proj)} fill={T.accent} fillOpacity={0.3} stroke={T.accent} strokeWidth={5} strokeLinejoin="round" />
        <line x1={c.x} y1={c.y} x2={sx.x} y2={sx.y} stroke={T.ink} strokeWidth={5} strokeDasharray="16 12" strokeLinecap="round" opacity={0.8} />
      </svg>
      <div style={{opacity: lay}}>
        {/* 역 */}
        <div style={{position: 'absolute', left: sx.x - 20, top: sx.y - 20, width: 40, height: 40, borderRadius: 20, background: T.ink, border: '6px solid #fff', boxSizing: 'border-box'}} />
        <div style={{position: 'absolute', left: sx.x + 30, top: sx.y - 30, background: T.ink, color: '#fff', borderRadius: 12, padding: '6px 14px', ...F, fontWeight: 700, fontSize: 28, whiteSpace: 'nowrap'}}>{d.station.name} <span style={{fontWeight: 500, fontSize: 22, color: '#c9ccd3'}}>{d.station.line}</span></div>
        <div style={{position: 'absolute', left: (c.x + sx.x) / 2 + 18, top: (c.y + sx.y) / 2 - 22, background: '#fff', borderRadius: 10, padding: '4px 12px', ...F, fontWeight: 700, fontSize: 26, color: T.ink, whiteSpace: 'nowrap'}}>직선 {d.station.dist.toLocaleString()}m</div>
        {/* 학교 */}
        {d.schools.map((s) => { const q = proj(s); return (
          <div key={s.name} style={{position: 'absolute', left: q.x - 10, top: q.y - 10, display: 'flex', alignItems: 'center', gap: 6}}>
            <div style={{width: 20, height: 20, borderRadius: 4, background: '#fff', border: `4px solid ${T.ink2}`, boxSizing: 'border-box'}} />
            <div style={{...F, fontWeight: 700, fontSize: 22, color: T.ink2, background: 'rgba(255,255,255,0.85)', borderRadius: 6, padding: '0 6px'}}>{s.name}</div>
          </div>); })}
        {/* 오른 폭 말풍선(단지 전체 ㎡당, 발표 전 1년 → 최근 1년) */}
        {d.neigh.map((n, i) => { const q = P(i === 0 && d.bubble ? d.bubble : n.ll); const main = i === 0; return (
          <div key={n.name} style={{position: 'absolute', left: q.x, top: q.y, transform: 'translate(-50%, -100%)', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
            <div style={{background: main ? T.accent : '#fff', color: main ? '#fff' : T.ink, borderRadius: 14, padding: main ? '8px 18px' : '6px 14px', textAlign: 'center', boxShadow: '0 6px 18px rgba(0,0,0,0.2)', whiteSpace: 'nowrap'}}>
              <div style={{...F, fontWeight: 700, fontSize: main ? 24 : 20, opacity: 0.9}}>{n.name}</div>
              <div style={{...F, fontWeight: 700, fontSize: main ? 40 : 30, lineHeight: 1.05}}>+{n.pct.toFixed(1)}%</div>
            </div>
            <div style={{width: 0, height: 0, borderLeft: '10px solid transparent', borderRight: '10px solid transparent', borderTop: `12px solid ${main ? T.accent : '#fff'}`}} />
          </div>); })}
      </div>
      {/* 정보 칸 */}
      <div style={{position: 'absolute', left: PANEL.x, top: PANEL.y, width: PANEL.w, bottom: CREDIT_H + 24, background: T.surface, borderRadius: 28, padding: '32px 40px', boxSizing: 'border-box',
        opacity: op, transform: `translateX(${(1 - op) * 80}px)`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <div style={{...F, fontWeight: 700, fontSize: 22, color: T.accent, background: T.soft, borderRadius: 8, padding: '3px 12px'}}>{d.tag}</div>
          <div style={{...F, fontWeight: 500, fontSize: 22, color: T.ink3}}>{d.addr}</div>
        </div>
        <div style={{...F, fontWeight: 700, fontSize: 54, color: T.ink, marginTop: 6}}>{d.name}</div>
        <div style={{display: 'flex', gap: 10, marginTop: 4}}>
          {d.steps.map((s, i) => <div key={s.date} style={{...F, fontWeight: 500, fontSize: 21, color: T.ink2, background: T.bg, borderRadius: 8, padding: '3px 10px', whiteSpace: 'nowrap'}}>{s.date} {s.what}</div>)}
        </div>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', rowGap: 12, columnGap: 20, marginTop: 14}}>
          {d.facts.map((x) => <div key={x.k}><div style={{...F, fontWeight: 500, fontSize: 20, color: T.ink3}}>{x.k}</div><div style={{...F, fontWeight: 700, fontSize: 30, color: T.ink}}>{x.v}</div></div>)}
        </div>
        {sec('전용 84㎡ 실거래', '점 하나 = 거래 하나 · 점선 = 선도지구 발표')}
        <Chart deals={d.deals} mark={d.mark} p={chartP} />
        {sec('최근 거래')}
        {d.recent.map((r) => (
          <div key={`${r.ym}${r.d}${r.fl}`} style={{display: 'flex', ...F, fontSize: 24, lineHeight: '36px', color: T.ink2}}>
            <div style={{width: 170, fontWeight: 500}}>{r.ym.replace('-', '.')}.{String(r.d).padStart(2, '0')}</div>
            <div style={{width: 120, fontWeight: 500}}>{r.fl}층</div>
            <div style={{fontWeight: 700, color: T.ink}}>{eokS(r.amt)}원</div>
          </div>))}
        {sec('주변 단지 오른 폭', '단지 전체 ㎡당 · 발표 전 1년 → 최근 1년')}
        {d.neigh.map((n, i) => (
          <div key={n.name} style={{display: 'flex', alignItems: 'center', gap: 14, height: 38}}>
            <div style={{width: 120, ...F, fontWeight: 700, fontSize: 24, color: T.ink}}>{n.name}</div>
            <div style={{flex: 1, height: 18, background: T.bg, borderRadius: 9}}><div style={{width: `${(n.pct / maxPct) * 100 * interpolate(f, [70, 110], [0, 1], CL)}%`, height: 18, borderRadius: 9, background: i === 0 ? T.accent : '#c3c8d0'}} /></div>
            <div style={{width: 96, textAlign: 'right', ...F, fontWeight: 700, fontSize: 26, color: i === 0 ? T.accent : T.ink2}}>+{n.pct.toFixed(1)}%</div>
          </div>))}
      </div>
      <CreditBar note={d.source} />
    </AbsoluteFill>
  );
};
