// BD-1 새 쇼츠(bd1s_v2, 12/18) 세로 1080×1920 견본 — 롱폼 견본(bd1s/Cards·Tour·Sonpum)의 카드·지도·손품을 세로로 다시 놓는다.
// 자리: 위 0~1536(80%)에만 내용 · 아래 20%는 유튜브 제목·버튼 자리라 비운다(경쟁 6편 실측, ep/BD-1/check/shorts_bench_1218.md).
// 토큰 parts/fm(바탕 #f6f7f9 · 카드 흰색 · 잉크 · 핵심 숫자만 주황) · 지도 OpenFreeMap(출처 늘 표시) · 사진 공공누리 제1유형(출처 늘 표시).
// bd1s/*는 다른 작업이 고치는 중이라 가져오지 않고, 필요한 계산만 아래에 따로 둔다.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {T, F, FONT_CSS} from '../parts/fm';
import {FrameMap, project, fitCam, MAP_SCALE, MAP_CREDIT, Cam} from '../parts/map';

export const VW = 1080, VH = 1920, SAFE_B = 1536;
const SIZE = {w: VW, h: VH};
const TEAL = '#00807a'; // 추가 선정 단지 — motion/DongMap TEAL과 같은 값
const GREY = '#d3d7de';

// ── 지도 계산(bd1s/geo.ts와 같은 식, 세로 크기) ──
const mx = (lng: number) => (lng + 180) / 360;
const my = (lat: number) => { const s = Math.sin((lat * Math.PI) / 180); return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
const ilng = (x: number) => x * 360 - 180;
const ilat = (y: number) => (360 / Math.PI) * Math.atan(Math.exp((0.5 - y) * 2 * Math.PI)) - 90;
const camFor = (lng: number, lat: number, zoom: number, px: number, py: number): Cam => {
  const ws = 512 * Math.pow(2, zoom) * MAP_SCALE;
  return {lng: ilng(mx(lng) - (px - VW / 2) / ws), lat: ilat(my(lat) - (py - VH / 2) / ws), zoom};
};
const pathOf = (polys: number[][][], proj: (p: {lng: number; lat: number}) => {x: number; y: number}) =>
  polys.map((r) => r.map(([lng, lat], i) => { const q = proj({lng, lat}); return `${i ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`; }).join('') + 'Z').join('');
const hideLabels = async (m: any) => {
  for (const id of ['highway-name-major', 'highway-name-minor', 'highway-name-path', 'water_name_point_label']) if (m.getLayer(id)) m.setLayoutProperty(id, 'visibility', 'none');
  if (m.getLayer('water_name_line_label')) m.setLayoutProperty('water_name_line_label', 'text-field', ['coalesce', ['get', 'name:ko'], '']);
  await new Promise<void>((r) => { m.once('idle', () => r()); m.triggerRepaint(); });
};

// 말 자막: 위 80% 안, 가운데. 흰 칸 위 잉크 굵은 글자(지도·사진 위에서도 읽히게)
const Sub: React.FC<{text: string; y: number}> = ({text, y}) => (
  <div style={{position: 'absolute', left: 60, right: 60, top: y, display: 'flex', justifyContent: 'center'}}>
    <div style={{background: T.surface, borderRadius: 20, padding: '18px 32px', ...F, fontWeight: 700, fontSize: 50, lineHeight: '66px', color: T.ink, textAlign: 'center', maxWidth: 960, wordBreak: 'keep-all'}}>{text}</div>
  </div>
);
// 지도 출처: 늘 보이는 자리(아래 20% 위)
const MapCredit: React.FC<{y: number; note?: string}> = ({y, note}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: y, background: 'rgba(16,17,20,0.72)', padding: '10px 40px', ...F, fontWeight: 500, fontSize: 24, lineHeight: '34px', color: '#f2f3f5'}}>
    <div>지도: {MAP_CREDIT}</div>{note ? <div>{note}</div> : null}
  </div>
);

// ── 1. 첫 1초 화면: 실사(선도지구 단지 샛별마을) 위 제목 2줄 + 답 숫자 카드 ──
type Bar = {name: string; n: string; v: number; on: boolean};
export type OpenData = {photo: string; photoCredit: string; title: string[]; chip: string; big: string; label: string; bars: Bar[]; sub: string};
export const VOpen: React.FC<{d: OpenData}> = ({d}) => {
  const max = Math.max(...d.bars.map((b) => b.v));
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <div style={{position: 'absolute', left: 0, top: 0, width: VW, height: 900, overflow: 'hidden'}}>
        <Img src={staticFile(d.photo)} style={{position: 'absolute', height: 900, left: -110, top: 0}} />
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.45) 30%, rgba(0,0,0,0) 52%)'}} />
        <div style={{position: 'absolute', right: 24, top: 720, background: 'rgba(16,17,20,0.6)', borderRadius: 8, padding: '4px 12px', ...F, fontWeight: 500, fontSize: 22, color: '#f2f3f5'}}>{d.photoCredit}</div>
      </div>
      <div style={{position: 'absolute', left: 60, right: 60, top: 150}}>
        {d.title.map((t, i) => (
          <div key={t} style={{...F, fontWeight: 700, fontSize: i ? 64 : 76, lineHeight: i ? '84px' : '96px', color: '#fff', textShadow: '0 0 3px rgba(0,0,0,0.9), 0 2px 14px rgba(0,0,0,0.6)'}}>{t}</div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 48, right: 48, top: 780, height: 600, background: T.surface, borderRadius: 20, padding: '44px 56px', boxSizing: 'border-box'}}>
        <div style={{...F, fontWeight: 700, fontSize: 30, color: T.ink2}}>{d.chip}</div>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 24, marginTop: 4}}>
          <div style={{...F, fontWeight: 700, fontSize: 200, lineHeight: '220px', color: T.accent, letterSpacing: -4}}>{d.big}</div>
        </div>
        <div style={{...F, fontWeight: 500, fontSize: 40, color: T.ink, marginTop: -4}}>{d.label}</div>
        <div style={{marginTop: 40}}>
          {d.bars.map((b) => (
            <div key={b.name} style={{display: 'flex', alignItems: 'center', gap: 20, height: 64}}>
              <div style={{width: 290, ...F, fontWeight: 700, fontSize: 32, color: T.ink, whiteSpace: 'nowrap'}}>{b.name}</div>
              <div style={{flex: 1, height: 36}}><div style={{width: `${(b.v / max) * 100}%`, height: 36, borderRadius: 10, background: b.on ? T.accent : GREY}} /></div>
              <div style={{width: 150, textAlign: 'right', ...F, fontWeight: 700, fontSize: 44, color: b.on ? T.accent : T.ink2}}>{b.v.toFixed(1)}%</div>
            </div>
          ))}
        </div>
      </div>
      <Sub text={d.sub} y={1410} />
    </AbsoluteFill>
  );
};

// ── 2. 지도: 선도지구 단지(주황)·추가 선정 단지(청록) 구역, 세로로 분당 전체 ──
type Zone = {id: string; name: string; polys: number[][][]; lng: number; lat: number};
export type MapData = {z1: Zone[]; z2: Zone[]; chip: string; legend: {c: 'a' | 't' | 'g'; text: string}[]; sub: string; note: string};
const ZSIDE: Record<string, 'l' | 'r'> = {saet: 'r', yang: 'l', sib2: 'r', imae1: 'l', sib1: 'l', park: 'l', pureun: 'r', hansol2: 'l'};
export const VMap: React.FC<{d: MapData}> = ({d}) => {
  const pts = [...d.z1, ...d.z2].flatMap((z) => z.polys.flat().map(([lng, lat]) => ({lng, lat})));
  const fit = fitCam(pts, {w: VW, h: 820}, 0.2, 0.04, 14);
  const cam = camFor(fit.lng, fit.lat, fit.zoom, 540, 850);
  const proj = (p: {lng: number; lat: number}) => project(cam, p, SIZE);
  const label = (z: Zone, color: string, tag: string) => {
    const c = proj(z); const side = ZSIDE[z.id] ?? 'r';
    return (
      <div key={z.id + 'l'} style={{position: 'absolute', top: c.y - 26, ...(side === 'r' ? {left: c.x + 34} : {right: VW - c.x + 34}),
        background: '#fff', borderRadius: 12, padding: '6px 14px', display: 'flex', alignItems: 'center', gap: 8, whiteSpace: 'nowrap'}}>
        <div style={{width: 14, height: 14, borderRadius: 4, background: color}} />
        <div style={{...F, fontWeight: 700, fontSize: 30, color: T.ink}}>{z.name}</div>
        {tag ? <div style={{...F, fontWeight: 700, fontSize: 22, color}}>{tag}</div> : null}
      </div>
    );
  };
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <FrameMap cam={cam} startCam={cam} prepare={hideLabels} />
      <svg width={VW} height={VH} style={{position: 'absolute', left: 0, top: 0}}>
        {d.z2.map((z) => <path key={z.id} d={pathOf(z.polys, proj)} fill={TEAL} fillOpacity={0.34} stroke={TEAL} strokeWidth={4} strokeLinejoin="round" />)}
        {d.z1.map((z) => <path key={z.id} d={pathOf(z.polys, proj)} fill={T.accent} fillOpacity={0.38} stroke={T.accent} strokeWidth={5} strokeLinejoin="round" />)}
      </svg>
      {d.z2.map((z) => label(z, TEAL, ''))}
      {d.z1.map((z) => label(z, T.accent, '선도지구'))}
      <div style={{position: 'absolute', left: 48, right: 48, top: 120, background: T.surface, borderRadius: 20, padding: '24px 32px'}}>
        <div style={{...F, fontWeight: 700, fontSize: 52, color: T.ink}}>{d.chip}</div>
        {d.legend.map((g) => (
          <div key={g.text} style={{display: 'flex', alignItems: 'center', gap: 12, marginTop: 10, ...F, fontWeight: 700, fontSize: 32, color: T.ink2}}>
            <div style={{width: 24, height: 24, borderRadius: 6, background: g.c === 'a' ? T.accent : g.c === 't' ? TEAL : GREY}} />{g.text}
          </div>
        ))}
      </div>
      <Sub text={d.sub} y={1278} />
      <MapCredit y={1450} note={d.note} />
    </AbsoluteFill>
  );
};

// ── 3. 손품(세로): 위 지도(단지 경계·역 직선거리·오른 폭 말풍선) + 아래 단지 정보 칸. 매물·호가 칸 없음(공인중개사법 제18조의2③) ──
type LL = [number, number];
export type SonpumVData = {name: string; addr: string; tag: string; ll: LL; poly: number[][][]; facts: {k: string; v: string}[];
  station: {name: string; line: string; ll: LL; dist: number}; neigh: {name: string; pct: number; tag: string; ll: LL}[];
  steps: {date: string; what: string; by: string}[]; bubble?: LL; deal84: {when: string; amt: string; v: number; on: boolean}[]; dealNote: string; source: string};
const MAP_H = 860;
export const VSonpum: React.FC<{d: SonpumVData}> = ({d}) => {
  // 단지 경계·역·말풍선 자리가 지도 칸(위 860px, 출처 띠·안내 칸 뺀 자리) 안에 다 들어오게
  const pts = [...d.poly.flat().map(([lng, lat]) => ({lng, lat})), ...[d.station.ll, ...d.neigh.map((n) => n.ll), ...(d.bubble ? [d.bubble] : [])].map(([lng, lat]) => ({lng, lat}))];
  const fit = fitCam(pts, {w: VW, h: 620}, 0.14, 0.1, 15);
  const cam = camFor(fit.lng, fit.lat, fit.zoom, 540, 470);
  const proj = (p: {lng: number; lat: number}) => project(cam, p, SIZE);
  const P = (ll: LL) => proj({lng: ll[0], lat: ll[1]});
  const c = P(d.ll), sx = P(d.station.ll);
  const maxV = Math.max(...d.deal84.map((x) => x.v));
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <div style={{position: 'absolute', left: 0, top: 0, width: VW, height: MAP_H, overflow: 'hidden'}}>
        <FrameMap cam={cam} startCam={cam} prepare={hideLabels} />
        <svg width={VW} height={VH} style={{position: 'absolute', left: 0, top: 0}}>
          <path d={pathOf(d.poly, proj)} fill={T.accent} fillOpacity={0.3} stroke={T.accent} strokeWidth={5} strokeLinejoin="round" />
          <line x1={c.x} y1={c.y} x2={sx.x} y2={sx.y} stroke={T.ink} strokeWidth={5} strokeDasharray="16 12" strokeLinecap="round" opacity={0.8} />
        </svg>
        <div style={{position: 'absolute', left: sx.x - 20, top: sx.y - 20, width: 40, height: 40, borderRadius: 20, background: T.ink, border: '6px solid #fff', boxSizing: 'border-box'}} />
        <div style={{position: 'absolute', left: sx.x - 30, top: sx.y - 30, transform: 'translateX(-100%)', background: T.ink, color: '#fff', borderRadius: 12, padding: '6px 14px', ...F, fontWeight: 700, fontSize: 30, whiteSpace: 'nowrap'}}>{d.station.name} <span style={{fontWeight: 500, fontSize: 22, color: '#c9ccd3'}}>{d.station.line}</span></div>
        <div style={{position: 'absolute', left: (c.x + sx.x) / 2 + 18, top: (c.y + sx.y) / 2 - 22, background: '#fff', borderRadius: 10, padding: '4px 12px', ...F, fontWeight: 700, fontSize: 28, color: T.ink, whiteSpace: 'nowrap'}}>직선 {d.station.dist.toLocaleString()}m</div>
        {d.neigh.map((n, i) => { const q = P(i === 0 && d.bubble ? d.bubble : n.ll); const main = i === 0; return (
          <div key={n.name} style={{position: 'absolute', left: q.x, top: q.y, transform: 'translate(-50%, -100%)', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
            <div style={{background: main ? T.accent : '#fff', color: main ? '#fff' : T.ink, borderRadius: 14, padding: main ? '8px 18px' : '6px 14px', textAlign: 'center', whiteSpace: 'nowrap'}}>
              <div style={{...F, fontWeight: 700, fontSize: main ? 26 : 22, opacity: 0.9}}>{n.name}</div>
              <div style={{...F, fontWeight: 700, fontSize: main ? 44 : 32, lineHeight: 1.05}}>+{n.pct.toFixed(1)}%</div>
            </div>
            <div style={{width: 0, height: 0, borderLeft: '10px solid transparent', borderRight: '10px solid transparent', borderTop: `12px solid ${main ? T.accent : '#fff'}`}} />
          </div>); })}
        <div style={{position: 'absolute', left: 32, top: 110, background: 'rgba(255,255,255,0.92)', borderRadius: 12, padding: '6px 14px', ...F, fontWeight: 500, fontSize: 22, color: T.ink2}}>단지 ㎡당 가격 오른 폭 · 발표 전 1년 → 최근 1년</div>
        <MapCredit y={MAP_H - 54} />
      </div>
      <div style={{position: 'absolute', left: 48, right: 48, top: MAP_H + 28, background: T.surface, borderRadius: 20, padding: '32px 44px', boxSizing: 'border-box'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <div style={{...F, fontWeight: 700, fontSize: 24, color: T.accent, background: T.soft, borderRadius: 8, padding: '3px 12px'}}>{d.tag} 단지</div>
          <div style={{...F, fontWeight: 500, fontSize: 24, color: T.ink3}}>{d.addr}</div>
        </div>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 18, marginTop: 6}}>
          <div style={{...F, fontWeight: 700, fontSize: 60, color: T.ink}}>{d.name}</div>
          <div style={{...F, fontWeight: 500, fontSize: 24, color: T.ink2}}>{d.facts.slice(0, 3).map((x) => x.v).join(' · ')}</div>
        </div>
        <div style={{display: 'flex', gap: 10, marginTop: 8}}>
          {d.steps.map((s) => <div key={s.date} style={{...F, fontWeight: 500, fontSize: 22, color: T.ink2, background: T.bg, borderRadius: 8, padding: '3px 10px', whiteSpace: 'nowrap'}}>{s.date} {s.what}</div>)}
        </div>
        <div style={{...F, fontWeight: 700, fontSize: 28, color: T.ink, marginTop: 26}}>{d.dealNote}</div>
        {d.deal84.map((x) => (
          <div key={x.when} style={{marginTop: 14}}>
            <div style={{display: 'flex', alignItems: 'baseline', gap: 18, ...F}}>
              <div style={{fontWeight: 500, fontSize: 30, color: T.ink2, width: 170}}>{x.when}</div>
              <div style={{fontWeight: 700, fontSize: 52, color: x.on ? T.accent : T.ink}}>{x.amt}</div>
            </div>
            <div style={{width: `${(x.v / maxV) * 100}%`, height: 28, borderRadius: 8, background: x.on ? T.accent : GREY, marginTop: 6}} />
          </div>
        ))}
        <div style={{marginTop: 28, ...F, fontWeight: 500, fontSize: 22, color: T.ink3}}>{d.source}</div>
      </div>
    </AbsoluteFill>
  );
};
